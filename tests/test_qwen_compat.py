"""Offline CPU regression tests for the Qwen3-VL checkpoint and M-RoPE APIs."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

import torch
from safetensors.torch import save_file
from transformers import Qwen3VLConfig, Qwen3VLForConditionalGeneration

from models.query import (
    Qwen3VLQueryConditioner,
    Qwen3VLQueryConditionerConfig,
    _QueryQwen3VLModel,
)
from models.qwen_multimodal_input import QueryMultimodalInputProtocol


class QwenCompatibilityTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.config = Qwen3VLQueryConditionerConfig(base_model_path=directory.name)
        self.qwen = Qwen3VLConfig(
            text_config=dict(
                vocab_size=32,
                hidden_size=32,
                intermediate_size=64,
                num_hidden_layers=1,
                num_attention_heads=2,
                num_key_value_heads=1,
                head_dim=16,
                rope_scaling=dict(rope_type="default", mrope_section=[2, 3, 3]),
            ),
            vision_config=dict(
                depth=1,
                hidden_size=32,
                intermediate_size=64,
                out_hidden_size=32,
                num_heads=2,
                deepstack_visual_indexes=[0],
                num_position_embeddings=16,
            ),
            vision_start_token_id=10,
            vision_end_token_id=11,
            image_token_id=12,
            video_token_id=13,
        )
        self.model = Qwen3VLForConditionalGeneration(self.qwen)
        self.qwen.save_pretrained(directory.name)

    def save_weights(self, state):
        save_file(
            state,
            Path(self.config.base_model_path) / "model.safetensors",
            metadata={"format": "pt"},
        )

    def test_extract_both_backbones_exactly(self):
        self.save_weights(self.model.state_dict())
        text = Qwen3VLQueryConditioner._load_text_backbone(self.config, torch.float32)
        vision = Qwen3VLQueryConditioner._load_visual_backbone(
            self.config, self.qwen, torch.float32
        )
        for loaded, source in (
            (text, self.model.model.language_model),
            (vision, self.model.model.visual),
        ):
            torch.testing.assert_close(loaded.state_dict(), source.state_dict(), atol=0, rtol=0)

    def test_missing_text_weight_is_rejected(self):
        state = self.model.state_dict()
        del state["model.language_model.embed_tokens.weight"]
        self.save_weights(state)
        with self.assertRaisesRegex(RuntimeError, "embed_tokens"):
            Qwen3VLQueryConditioner._load_text_backbone(self.config, torch.float32)

    def test_unexpected_vision_weight_is_rejected(self):
        state = self.model.state_dict()
        state["model.visual.unknown"] = torch.ones(1)
        self.save_weights(state)
        with self.assertRaisesRegex(RuntimeError, "unknown"):
            Qwen3VLQueryConditioner._load_visual_backbone(self.config, self.qwen, torch.float32)

    def test_only_the_video_placeholder_loses_its_outer_boundaries(self):
        processor = Mock(
            vision_start_token="<start>", vision_end_token="<end>", video_token="<video>"
        )
        processor.apply_chat_template.return_value = (
            "prefix<Video 1>: <start><video><end> <Picture 1>: <start><image><end>"
        )
        processor.tokenizer.return_value = {"input_ids": [1]}
        processor.return_value = dict(
            input_ids=torch.tensor([[1, 2]]), attention_mask=torch.ones(1, 2)
        )
        video = torch.zeros(1, 3, 3, 32, 32)
        QueryMultimodalInputProtocol(processor, self.config)._prepare_inputs(
            ["Use <Picture 1>."],
            video,
            [24.0],
            video[:, :1],
            torch.tensor([[0]]),
            torch.tensor([[0]]),
        )
        self.assertEqual(
            processor.call_args.kwargs["text"],
            ["prefix<Video 1>: <video> <Picture 1>: <start><image><end>"],
        )

    def test_video_and_image_positions_with_and_without_type_ids(self):
        model = _QueryQwen3VLModel(
            self.qwen, self.model.model.language_model, self.model.model.visual
        )
        # One 2x2 video grid followed by a single image patch and right padding.
        ids = torch.tensor([[10, 13, 13, 13, 13, 11, 10, 12, 11, 0]])
        tokens = dict(
            input_ids=ids,
            attention_mask=ids.ne(0).long(),
            video_grid_thw=torch.tensor([[1, 4, 4]]),
            image_grid_thw=torch.tensor([[1, 2, 2]]),
        )
        expected = torch.tensor(
            [
                [0, 1, 1, 1, 1, 3, 4, 5, 6],
                [0, 1, 1, 2, 2, 3, 4, 5, 6],
                [0, 1, 2, 1, 2, 3, 4, 5, 6],
            ]
        )
        torch.testing.assert_close(model.prefix_positions(tokens)[:, 0, :-1], expected)
        tokens["mm_token_type_ids"] = torch.tensor([[0, 2, 2, 2, 2, 0, 0, 1, 0, 0]])
        torch.testing.assert_close(model.prefix_positions(tokens)[:, 0, :-1], expected)
