/* ==========================================================================
   MoBack Project Homepage — Cinema Focus Hero, Retina Vector Stage & i18n
   ========================================================================== */

const OUR_RESULTS = {
  film: {
    labelEn: "Classic Films",
    labelZh: "经典电影",
    badgeEn: "Feature Film Generalization",
    badgeZh: "经典电影片段泛化",
    items: [
      {
        id: "Truman",
        titleEn: "The Truman Show — Starry cosmic sky",
        titleZh: "《楚门的世界》— 星河之门",
        promptShortEn: "Replace the blue wall with a star-filled night sky. Retain the man and doorway.",
        promptShortZh: "将蓝色天幕墙替换为璀璨星空，保留人物鞠躬动作与黑色门框。",
        colsEn: ["Source (The Truman Show)", "MoBack"],
        colsZh: ["源视频（《楚门的世界》）", "MoBack"],
        takeawayEn: "Unseen 81-frame film clip edited by MoBack: preserves the dark doorway geometry, narrow platform, and Truman's farewell bow while replacing the studio sky wall.",
        takeawayZh: "未参与训练的 81 帧经典电影片段：精准保持门框几何与告别动作，自然替换背景星空与星光照明。",
        prompt: "Replace the blue wall with a star-filled night sky. Retain the man and doorway.",
        video: "assets/gallery/ours_film/1/video.mp4",
        poster: "assets/gallery/ours_film/1/poster.jpg"
      },
      {
        id: "Odyssey",
        titleEn: "A Chinese Odyssey — Lantern-lit canal",
        titleZh: "《大话西游》— 蓝调灯火水乡",
        promptShortEn: "Place the embracing couple beside a lantern-lit canal.",
        promptShortZh: "将相拥的二人置入蓝调时刻灯火辉煌的水乡运河旁。",
        colsEn: ["Source (A Chinese Odyssey)", "MoBack"],
        colsZh: ["源视频（《大话西游》）", "MoBack"],
        takeawayEn: "Transforms the warm studio backdrop into a lantern-lit canal at blue hour while preserving subtle facial expressions, hair strands, and period costumes.",
        takeawayZh: "将棚内暖黄背景替换为蓝调水乡与红灯笼倒影，细腻保留人物神情、发丝与古装服饰。",
        prompt: "Place the embracing couple beside a lantern-lit canal.",
        video: "assets/gallery/ours_film/2/video.mp4",
        poster: "assets/gallery/ours_film/2/poster.jpg"
      },
      {
        id: "Joker",
        titleEn: "Joker — Neon-lit alley after rain",
        titleZh: "《小丑》— 雨后霓虹街巷",
        promptShortEn: "Place the man in a neon-lit alley after rain. Retain his makeup and red suit.",
        promptShortZh: "将人物置入雨后霓虹街巷，保留小丑妆容与红色西装质感。",
        colsEn: ["Source (Joker)", "MoBack"],
        colsZh: ["源视频（《小丑》）", "MoBack"],
        takeawayEn: "Synthesizes a rain-slicked neon city alley while casting balanced cyan and magenta rim lighting across the preserved makeup and red suit fabric.",
        takeawayZh: "生成雨后湿润霓虹街巷，并在不破坏原有妆容纹理的前提下投射青紫双色轮廓光。",
        prompt: "Place the man in a neon-lit alley after rain. Retain his makeup and red suit.",
        video: "assets/gallery/ours_film/3/video.mp4",
        poster: "assets/gallery/ours_film/3/poster.jpg"
      }
    ]
  },
  task_a: {
    labelEn: "Task A · Text Guidance",
    labelZh: "Task A · 文本引导",
    badgeEn: "Task A · Real-World Text Guidance",
    badgeZh: "Task A · 实拍文本引导",
    items: [
      {
        id: "Patio",
        titleEn: "Indoor counter → Outdoor desert balcony patio",
        titleZh: "室内吧台 → 户外沙漠露台沙发",
        promptShortEn: "Move the man from the indoor counter to an outdoor balcony patio with a sofa.",
        promptShortZh: "将室内吧台旁的男士移至户外沙漠露台沙发上，并匹配右侧日光。",
        colsEn: ["Source", "MoBack"],
        colsZh: ["源视频", "MoBack"],
        takeawayEn: "Replaces the entire indoor room and counter with a grey sofa, agave planter, and sunlit desert terrace while relighting the actor from the right.",
        takeawayZh: "完整替换室内背景与白色吧台为户外露台、沙发与沙漠远景，并从右侧重打暖调日光。",
        prompt: "Move the man from the indoor counter to an outdoor balcony patio with a sofa and sunlit desert terrace behind the glass railing, relighting him with warm directional sunlight.",
        video: "assets/gallery/ours_a/1/video.mp4",
        poster: "assets/gallery/ours_a/1/poster.jpg"
      },
      {
        id: "Blaze",
        titleEn: "Green screen → Roaring fire blaze",
        titleZh: "绿幕实拍 → 烈焰火光背景",
        promptShortEn: "Replace the green screen with a roaring fire blaze behind the two men.",
        promptShortZh: "将绿幕替换为熊熊燃烧的烈焰背景，为前景人物打上强烈暖橙轮廓光。",
        colsEn: ["Source", "MoBack"],
        colsZh: ["源视频", "MoBack"],
        takeawayEn: "Eliminates green spill completely, normalizes Log footage contrast, and casts dramatic flickering orange rim lighting onto both actors.",
        takeawayZh: "彻底消除绿幕溢色并校正 Log 灰片对比度，同时为两位演员投射逼真的动态火焰边缘光。",
        prompt: "Replace the green screen with a vibrant, intense fire blaze with floating sparks in shallow depth of field, normalizing Log contrast and casting warm orange rim lighting onto both men.",
        video: "assets/gallery/ours_a/7/video.mp4",
        poster: "assets/gallery/ours_a/7/poster.jpg"
      },
      {
        id: "Village",
        titleEn: "Blue screen village set → Sunset karst mountains",
        titleZh: "蓝幕古装院落 → 日落喀斯特群山",
        promptShortEn: "Replace the blue screen above the village set with karst mountains under a sunset sky.",
        promptShortZh: "将古装院落后的蓝幕替换为日落晚霞下的喀斯特群山，并统一金色夕阳调色。",
        colsEn: ["Source", "MoBack"],
        colsZh: ["源视频", "MoBack"],
        takeawayEn: "Extends the historical village rooftops seamlessly into distant karst peaks at golden hour, adding warm sunset highlights across the courtyard and foliage.",
        takeawayZh: "无缝延展古装院落屋檐至远景日落山峦，并为院内竹林与瓦顶添加统一的金色夕阳高光。",
        prompt: "Replace the blue production screen behind the village courtyard with rolling karst mountains beneath a warm golden-hour sunset sky, matching contrast and golden highlights across the set.",
        video: "assets/gallery/ours_a/9/video.mp4",
        poster: "assets/gallery/ours_a/9/poster.jpg"
      }
    ]
  },
  task_b: {
    labelEn: "Task B · Background Reference",
    labelZh: "Task B · 背景图参考",
    badgeEn: "Task B · Background-Image Conditioned",
    badgeZh: "Task B · 背景图条件替换",
    items: [
      {
        id: "Gallery",
        titleEn: "Dancers placed into a sunlit modern art gallery",
        titleZh: "现代美术馆展厅中的舞者",
        promptShortEn: "Place the dancers in the gallery shown in the background image under soft overhead light.",
        promptShortZh: "参照现代美术馆背景图，将舞者融入柔和顶光展厅并生成地面接触投影。",
        colsEn: ["Source", "Background Image", "MoBack"],
        colsZh: ["源视频", "目标背景图", "MoBack"],
        takeawayEn: "Preserves multi-person choreography while faithfully reproducing the architectural ceiling grid, sunlit windows, and soft contact shadows on the gallery floor.",
        takeawayZh: "在保留多人舞蹈轨迹的同时，精准还原展厅顶棚结构与柔和的地面接触投影。",
        prompt: "Place the retained dancers into the gallery space shown in the background image, relighting them with soft diffuse overhead illumination and rendering subtle contact shadows onto the floor.",
        video: "assets/gallery/ours_b/5/video.mp4",
        poster: "assets/gallery/ours_b/5/poster.jpg"
      },
      {
        id: "Hangar",
        titleEn: "Three performers in a cool-lit sci-fi hangar",
        titleZh: "冷色科幻机库中的三位表演者",
        promptShortEn: "Place the three performers in the sci-fi hangar shown in the background image.",
        promptShortZh: "将三名武术表演者置入科幻机库背景图，并匹配冷蓝金属室内光影。",
        colsEn: ["Source", "Background Image", "MoBack"],
        colsZh: ["源视频", "目标背景图", "MoBack"],
        takeawayEn: "Replaces the outdoor courtyard with the metallic hangar bay and relights all three performers to match the cool blue interior atmosphere.",
        takeawayZh: "精准还原机库金属地板与空间纵深，并将前景三人重打光至冷峻的室内蓝调环境。",
        prompt: "Replace the outdoor grass and pavilion with the sci-fi hangar shown in the background image, relighting the three performers to match the cool blue interior illumination.",
        video: "assets/gallery/ours_b/3/video.mp4",
        poster: "assets/gallery/ours_b/3/poster.jpg"
      },
      {
        id: "Dojo",
        titleEn: "Performers in a torchlit martial arts dojo",
        titleZh: "火炬武道馆中的对练场景",
        promptShortEn: "Place the characters in the dojo shown in the background image, with flickering braziers.",
        promptShortZh: "依据武道馆背景图替换环境，点亮动态火盆并投射斜射暖光阴影。",
        colsEn: ["Source", "Background Image", "MoBack"],
        colsZh: ["源视频", "目标背景图", "MoBack"],
        takeawayEn: "Grounds the actors onto the circular dojo floor from the reference image while animating flickering brazier flames and directional sunlight shadows.",
        takeawayZh: "严格对齐参考图圆形道场地面结构，同时生成跳动火光与匹配的斜射人物阴影。",
        prompt: "Place the retained characters into the dojo scene shown in the background image, animating flickering flames in the braziers and casting directional warm shadows onto the wooden floor.",
        video: "assets/gallery/ours_b/1/video.mp4",
        poster: "assets/gallery/ours_b/1/poster.jpg"
      }
    ]
  },
  task_c: {
    labelEn: "Task C · Keyframe Propagation",
    labelZh: "Task C · 关键帧传播",
    badgeEn: "Task C · Edited-Frame Propagation",
    badgeZh: "Task C · 实拍编辑帧传播",
    items: [
      {
        id: "Lakeside",
        narrowFit: true,
        titleEn: "Green-screen dancer → Lakeside city skyline",
        titleZh: "绿幕舞者 → 湖畔城市天际线",
        promptShortEn: "Replace the green backdrop with the lakeside setting of the edited reference frame.",
        promptShortZh: "根据第 41 帧参考将绿幕替换为湖畔与高楼天际线，消除绿色边缘溢色。",
        colsEn: ["Source", "Reference (f41)", "MoBack"],
        colsZh: ["源视频", "参考编辑帧 (f41)", "MoBack"],
        takeawayEn: "Propagates the single edited anchor frame (f41) across the entire dance sequence with rock-solid high-rises, water reflections, and clean chroma spill removal.",
        takeawayZh: "由第 41 帧单锚点向全片稳定传播湖面倒影与城市建筑，彻底去除舞者发丝与衣边的绿幕溢色。",
        prompt: "Replace the green backdrop with the outdoor lakeside setting provided in Reference (f41), keeping the wooden floor, lake reflections, and distant high-rises consistent while eliminating green chroma fringing.",
        video: "assets/gallery/ours_c/1/video.mp4",
        poster: "assets/gallery/ours_c/1/poster.jpg"
      },
      {
        id: "Alpine",
        titleEn: "Blue studio → Alpine flower hills & snowy peaks",
        titleZh: "蓝幕棚拍 → 高山花田与雪峰",
        promptShortEn: "Replace the studio with rolling alpine flower hills and distant snowy peaks.",
        promptShortZh: "由第 12/38/42 帧多锚点引导，将棚拍蓝幕替换为高山花海与远景雪山。",
        colsEn: ["Source", "Reference (f12, f38, f42)", "MoBack"],
        colsZh: ["源视频", "参考编辑帧 (f12, f38, f42)", "MoBack"],
        takeawayEn: "Uses three edited anchor frames (f12, f38, f42) to extend the foreground flowerbed into an alpine valley while maintaining natural floral occlusion around moving actors.",
        takeawayZh: "通过三帧锚点协同控制，将棚内花丛无缝延展至高山花海与雪山，并保持行进演员的脚部自然遮挡。",
        prompt: "Extend the floral landscape and replace all studio equipment with rolling alpine flower hills and distant snowy peaks across f12, f38, and f42, maintaining natural floral occlusion for moving actors.",
        video: "assets/gallery/ours_c/7/video.mp4",
        poster: "assets/gallery/ours_c/7/poster.jpg"
      },
      {
        id: "Coral",
        titleEn: "Blue studio cavern → Glowing coral underwater cavern",
        titleZh: "蓝幕洞穴 → 荧光珊瑚海底洞窟",
        promptShortEn: "Replace the blue backing with an underwater cavern with glowing coral.",
        promptShortZh: "由第 19 帧引导将蓝幕洞口替换为荧光珊瑚海底洞窟，并统一深海冷色影调。",
        colsEn: ["Source", "Reference (f19)", "MoBack"],
        colsZh: ["源视频", "参考编辑帧 (f19)", "MoBack"],
        takeawayEn: "Replaces the upper-left studio backing with deep underwater rock formations and glowing pink/cyan corals while grading Log footage into rich high-contrast teal.",
        takeawayZh: "在保留岩洞前景与人物表演的同时，将蓝幕区替换为发光珊瑚海底洞穴并完成全片深海调色。",
        prompt: "Replace the upper-left blue studio backing with the deep underwater cavern from Reference (f19), adding glowing pink and cyan coral flora and grading the Log footage into a consistent teal underwater palette.",
        video: "assets/gallery/ours_c/9/video.mp4",
        poster: "assets/gallery/ours_c/9/poster.jpg"
      }
    ]
  }
};

const BASELINE_COMPARISONS = [
  {
    id: "A108",
    group: "Task A",
    tag: "Task A · MoBack-Bench",
    promptEn: "Replace the blue screen with green fields, red pennants and distant hills. Keep the wooden platform.",
    promptZh: "将蓝幕替换为绿茵草地、红旗与远山，保留木质高台与人物马匹。",
    colsTop: ["Source", "Sparkle", "FlowPortal", "MiniMax-H3", "Kiwi-Edit"],
    colsBottom: ["Editto", "Bernini", "Wan 3.0", "MoBack-Turbo", "MoBack-Base"],
    titleEn: "Historical courtyard blue screen → Flag-lined field",
    titleZh: "Task A · 古装院落蓝幕 → 红旗草地",
    noteEn: "Editto leaves the blue screen unreplaced and FlowPortal darkens the shot; MoBack replaces the backdrop with sunlit green fields and pennants while keeping every horse and wooden railing intact.",
    noteZh: "Editto 仍留有蓝幕，FlowPortal 整体偏暗；MoBack 精准替换为阳光草地与红旗，并完整保留马匹与木台前景。",
    video: "assets/gallery/baselines/A108/video.mp4",
    poster: "assets/gallery/baselines/A108/poster.jpg"
  },
  {
    id: "C022",
    group: "Task C",
    tag: "Task C · MoBack-Bench",
    promptEn: "Keep the boardwalk sunlit and the box in place as the dancer moves.",
    promptZh: "根据第 17 帧参考保持阳光木栈道与地面道具稳定，保留舞者完整动作。",
    colsTop: ["Source", "Reference (f17)", "Target", "ID-V2V"],
    colsBottom: ["MiniMax-H3", "Bernini", "MoBack-Turbo", "MoBack-Base"],
    titleEn: "Green-screen dancer → Sunlit boardwalk (Frame 17)",
    titleZh: "Task C · 绿幕红衣舞者 → 阳光木栈道",
    noteEn: "MiniMax-H3 leaks the green screen at frame 34 and Bernini loses the raised-knee pose at frame 48; MoBack keeps both clean removal and faithful pose choreography.",
    noteZh: "MiniMax-H3 在第 34 帧残留绿幕，Bernini 第 48 帧丢失抬膝姿势；MoBack 同时保住抠像洁净度与舞步姿态。",
    video: "assets/gallery/baselines/C022/video.mp4",
    poster: "assets/gallery/baselines/C022/poster.jpg"
  },
  {
    id: "C123",
    group: "Task C",
    tag: "Task C · MoBack-Bench",
    promptEn: "Replace the blue screen with rolling green hills and a cloudy sky behind the fighters.",
    promptZh: "以第 13、24 帧为锚点将蓝幕替换为起伏青山与云天，保留打斗站位与兵器。",
    colsTop: ["Source", "Reference (f13, f24)", "Target", "ID-V2V"],
    colsBottom: ["MiniMax-H3", "Bernini", "MoBack-Turbo", "MoBack-Base"],
    titleEn: "Actors sparring on platform → Green hillside (Frames 13, 24)",
    titleZh: "Task C · 木台交手 → 户外山坡",
    noteEn: "MiniMax-H3 shifts actor blocking and Bernini blurs overlapping weapons; MoBack preserves the horizontal staff geometry and exact actor timing.",
    noteZh: "MiniMax-H3 改变站位，Bernini 兵器交叠处模糊；MoBack 完整保留横杆方向与演员站位节奏。",
    video: "assets/gallery/baselines/C123/video.mp4",
    poster: "assets/gallery/baselines/C123/poster.jpg"
  },
  {
    id: "C032",
    group: "Task C",
    tag: "Task C · MoBack-Bench",
    promptEn: "Place the dancer in a bright white studio with gently moving sheer fabrics.",
    promptZh: "以第 41 帧为参考将绿幕舞者置入柔和轻纱飘动的明亮白棚。",
    colsTop: ["Source", "Reference (f41)", "Target", "ID-V2V"],
    colsBottom: ["MiniMax-H3", "Bernini", "MoBack-Turbo", "MoBack-Base"],
    titleEn: "Dancer with ribbons → Bright white studio (Frame 41)",
    titleZh: "Task C · 舞者与飘带 → 明亮白棚",
    noteEn: "ID-V2V introduces a dark edge curtain and Bernini tints the white studio purple; MoBack maintains the clean bright neutral studio across every frame.",
    noteZh: "ID-V2V 边缘出现黑条，Bernini 使白棚偏紫；MoBack 准确保持干净明亮的中性白棚效果。",
    video: "assets/gallery/baselines/C032/video.mp4",
    poster: "assets/gallery/baselines/C032/poster.jpg"
  },
  {
    id: "C149",
    group: "Task C",
    tag: "Task C · Propagation",
    promptEn: "Propagate the underwater background and lighting of the edited frame through the video.",
    promptZh: "将第 44 帧的深海珊瑚礁背景与水下光照稳定传播至整段潜水视频。",
    colsTop: ["Source", "Reference (f44)", "Target", "MiniMax-H3"],
    topPad: true,
    colsBottom: ["ID-V2V", "Bernini", "Wan 3.0", "MoBack-Turbo", "MoBack-Base"],
    titleEn: "Underwater swimmer → Coral reef propagation (Frame 44)",
    titleZh: "Task C · 潜水员 → 珊瑚礁传播",
    noteEn: "MiniMax-H3 and Wan 3.0 revert to gray source rocks outside the reference frame and ID-V2V breaks; MoBack propagates coral and underwater blue light stably across the shot.",
    noteZh: "MiniMax-H3 与 Wan 3.0 在非参考帧退回原灰岩，ID-V2V 断裂；MoBack 稳定传播珊瑚水色至全片。",
    video: "assets/gallery/baselines/C149/video.mp4",
    poster: "assets/gallery/baselines/C149/poster.jpg"
  },
  {
    id: "0179",
    group: "OpenVE",
    tag: "OpenVE-Bench",
    promptEn: "Place the black Hyundai SUV on a tropical beach at sunset. Keep the vehicle and its occupant still.",
    promptZh: "将黑色现代 SUV 置入落日热带海滩，完整保留车头几何与车内乘员。",
    colsTop: ["Source", "Sparkle", "FlowPortal", "MiniMax-H3", "Kiwi-Edit"],
    colsBottom: ["Editto", "Bernini", "MoBack-Turbo", "MoBack-Base"],
    bottomPad: true,
    titleEn: "Black Hyundai SUV → Sunset tropical beach",
    titleZh: "OpenVE · 黑色 SUV → 落日海滩",
    noteEn: "MiniMax-H3 deletes the entire SUV along with the background; MoBack retains the grille, windshield, and occupant while casting warm sunset reflections.",
    noteZh: "MiniMax-H3 将整辆 SUV 一并抹除；MoBack 完整保留车头几何、车标与夕阳反光。",
    video: "assets/gallery/baselines/0179/video.mp4",
    poster: "assets/gallery/baselines/0179/poster.jpg"
  },
  {
    id: "0167",
    group: "OpenVE",
    tag: "OpenVE-Bench",
    promptEn: "Move the scene onto a luxury yacht deck at sunset. Keep the man and the car still.",
    promptZh: "将人物与车辆移至夕照豪华游艇甲板，保持前景比例与相对位置。",
    colsTop: ["Source", "Sparkle", "FlowPortal", "MiniMax-H3", "Kiwi-Edit"],
    colsBottom: ["Editto", "Bernini", "MoBack-Turbo", "MoBack-Base"],
    bottomPad: true,
    titleEn: "Person and car → Luxury yacht deck at sunset",
    titleZh: "OpenVE · 人与车 → 夕照游艇甲板",
    noteEn: "Preserves exact person-to-vehicle spatial scale while integrating ocean waves, seagulls, and warm golden sunset illumination.",
    noteZh: "严格保留人与车的相对比例与站位，同时自然融合海浪、海鸥与甲板夕阳光照。",
    video: "assets/gallery/baselines/0167/video.mp4",
    poster: "assets/gallery/baselines/0167/poster.jpg"
  },
  {
    id: "0151",
    group: "OpenVE",
    tag: "OpenVE-Bench",
    promptEn: "Place the child in a vintage toy workshop with warm sunlight, gently moving toys and floating dust.",
    promptZh: "将孩子置入暖阳洒入、光尘浮动的复古木质玩具工坊。",
    colsTop: ["Source", "Sparkle", "FlowPortal", "MiniMax-H3", "Kiwi-Edit"],
    colsBottom: ["Editto", "Bernini", "MoBack-Turbo", "MoBack-Base"],
    bottomPad: true,
    titleEn: "Child → Vintage toy workshop",
    titleZh: "OpenVE · 孩子 → 复古玩具工坊",
    noteEn: "Reconstructs a bustling wooden toy workshop with warm window sunlight while preserving foreground occlusion and natural gaze.",
    noteZh: "在保留孩子朝向与前景遮挡的同时，生成光影丰富的复古木质玩具工坊。",
    video: "assets/gallery/baselines/0151/video.mp4",
    poster: "assets/gallery/baselines/0151/poster.jpg"
  }
];

const T2V_CASES = [
  {
    id: "airplane_train",
    labelEn: "Airplane & Train",
    labelZh: "飞机与列车",
    prompt: "an airplane and a train  (seed 2027)",
    noteEn: "Without vision-based KD, the MLLM-conditioned DiT generates only the train. After Stage-1 KD from umT5, both the airplane in flight and the train appear together consistently.",
    noteZh: "未做视觉知识蒸馏前模型只生成列车；经第一阶段 umT5 视觉蒸馏后，飞机与列车持续稳定同框。",
    video: "assets/gallery/t2v/airplane_train/video.mp4",
    poster: "assets/gallery/t2v/airplane_train/poster.jpg"
  },
  {
    id: "glove_skateboard",
    labelEn: "Glove & Skateboard",
    labelZh: "棒球手套与滑板",
    prompt: "a baseball glove and a skateboard",
    noteEn: "Without KD, the model collapses to an unrelated black boot. Stage-1 KD restores accurate semantic grounding with a leather baseball glove beside the skateboard.",
    noteZh: "未蒸馏分支错误生成了一只靴子；经第一阶段视觉蒸馏后，精准呈现棕色棒球手套与滑板。",
    video: "assets/gallery/t2v/glove_skateboard/video.mp4",
    poster: "assets/gallery/t2v/glove_skateboard/poster.jpg"
  },
  {
    id: "knife_spoon",
    labelEn: "Knife Left of Spoon",
    labelZh: "餐刀在勺子左侧",
    prompt: "a knife on the left of a spoon, front view",
    noteEn: "Without KD, the knife lies horizontally beneath the spoon. Stage-1 KD recovers the requested left-right spatial relationship side by side.",
    noteZh: "未蒸馏前餐刀位于勺子下方；蒸馏后恢复精准的“餐刀在左、勺子在右”空间关系。",
    video: "assets/gallery/t2v/knife_spoon/video.mp4",
    poster: "assets/gallery/t2v/knife_spoon/poster.jpg"
  },
  {
    id: "pizza_donut",
    labelEn: "Pizza on Donut",
    labelZh: "披萨在甜甜圈上方",
    prompt: "a pizza on the top of a donut, front view",
    noteEn: "Without KD, the two foods merge ambiguously; Stage-1 KD clearly places the pizza slice cleanly above the donut.",
    noteZh: "未蒸馏前两个物体发生混淆叠合；蒸馏后清晰呈现出“披萨在甜甜圈上方”的组合结构。",
    video: "assets/gallery/t2v/pizza_donut/video.mp4",
    poster: "assets/gallery/t2v/pizza_donut/poster.jpg"
  }
];

const CHAPTERS = [
  { t: 0, ts: "00:00", en: "Opening", zh: "开场混剪" },
  { t: 16, ts: "00:16", en: "Text Guidance", zh: "文本引导" },
  { t: 26, ts: "00:26", en: "BG Image", zh: "背景图引导" },
  { t: 32, ts: "00:32", en: "Keyframes", zh: "关键帧引导" },
  { t: 40, ts: "00:40", en: "Comparison", zh: "方法对比" },
  { t: 45, ts: "00:45", en: "Many Worlds", zh: "一镜多境" }
];

const TABLES = {
  task_a: {
    labelEn: "MoBack-Bench · Task A",
    labelZh: "MoBack-Bench · Task A",
    highlights: [
      {
        tone: "blue",
        val: "95.69",
        tagEn: "PCK · #1 Pose Fidelity",
        tagZh: "PCK · 姿态保真第一",
        descEn: "+3.48 over Bernini (92.21) with 0.8822 DINO-P foreground identity.",
        descZh: "领先最强基线 Bernini +3.48，前景身份 DINO-P 达 0.8822。"
      },
      {
        tone: "orange",
        val: "50× Faster",
        valZh: "提速 50×",
        tagEn: "45.67s vs. 2280s",
        tagZh: "45.67s 对比 2280s",
        descEn: "MoBack-Turbo runs 14× faster than MoBack-Base and 50× faster than Bernini.",
        descZh: "MoBack-Turbo 相比 Base 提速 14×，相比 Bernini 提速 50×。"
      },
      {
        tone: "blue",
        val: "6 / 7 Best",
        valZh: "6 / 7 项第一",
        tagEn: "Quality & Motion",
        tagZh: "画质与运动全面领先",
        descEn: "Top score in FP (3.94), FH (3.65), VQ (3.77), TM (3.95), DINO-P, and PCK.",
        descZh: "在前景保持、光照融合、画质、运动、DINO-P 与 PCK 6 项指标夺冠。"
      }
    ],
    headers: ["Method", "CA↑", "FP↑", "FH↑", "VQ↑", "TM↑", "DINO-P↑", "PCK↑", "Time (s)↓"],
    noteEn: "MoBack-Bench Task A (Text-Guided Replacement). Bold marks best, underlined marks second-best. Time is measured per 49-frame 720p video on an NVIDIA H200 GPU.",
    noteZh: "MoBack-Bench Task A（文本引导背景替换）。加粗为最优，下划线为次优；耗时为单卡 NVIDIA H200 生成 49 帧 720p 视频的平均时间。",
    rows: [
      ["Sparkle", "3.43", "3.06", "3.08", "2.98", "2.99", "0.7703", "86.66", "<span class='second'>41.69</span>"],
      ["FlowPortal", "2.51", "2.29", "2.53", "2.71", "2.37", "0.5091", "67.94", "142.28"],
      ["MiniMax-H3", "3.68", "3.55", "<span class='second'>3.57</span>", "<span class='second'>3.67</span>", "3.22", "0.6159", "65.86", "—"],
      ["Kiwi-Edit", "3.15", "3.08", "3.00", "2.85", "3.16", "0.7718", "90.37", "<span class='best'>40.82</span>"],
      ["Editto (Ditto)", "2.89", "2.69", "2.79", "2.80", "2.96", "0.6322", "81.84", "703.26"],
      ["Bernini", "<span class='best'>3.91</span>", "3.67", "3.42", "3.50", "3.83", "0.8120", "92.21", "2280.10"],
      ["MoBack-Base (Ours)", "<span class='second'>3.78</span>", "<span class='second'>3.82</span>", "3.45", "3.63", "<span class='second'>3.91</span>", "<span class='second'>0.8598</span>", "<span class='second'>94.28</span>", "642.00"],
      ["MoBack-Turbo (Ours)", "<span class='second'>3.78</span>", "<span class='best'>3.94</span>", "<span class='best'>3.65</span>", "<span class='best'>3.77</span>", "<span class='best'>3.95</span>", "<span class='best'>0.8822</span>", "<span class='best'>95.69</span>", "45.67"]
    ]
  },
  task_b: {
    labelEn: "MoBack-Bench · Task B",
    labelZh: "MoBack-Bench · Task B",
    highlights: [
      {
        tone: "orange",
        val: "+6.43 dB",
        tagEn: "PSNR Gain vs. Best",
        tagZh: "PSNR 领先最强基线",
        descEn: "23.76 dB PSNR vs. Bernini's 17.33 dB, with 0.7829 SSIM fidelity.",
        descZh: "PSNR 达 23.76 dB（Bernini 为 17.33 dB），SSIM 达 0.7829。"
      },
      {
        tone: "blue",
        val: "0.1237",
        tagEn: "LPIPS · 2.3× Lower Error",
        tagZh: "LPIPS 感知误差减半",
        descEn: "More than 56% lower perceptual error than the closest competitor (0.2821).",
        descZh: "感知误差较次优基线（0.2821）大幅降低超过 56%。"
      },
      {
        tone: "orange",
        val: "78× Faster",
        valZh: "提速 78×",
        tagEn: "48.34s on H200",
        tagZh: "单视频仅需 48.34s",
        descEn: "13.6× faster than MoBack-Base and 78× faster than Bernini (3768s).",
        descZh: "较 MoBack-Base 提速 13.6×，较 Bernini（3768s）提速 78×。"
      }
    ],
    headers: ["Method", "CA↑", "FP↑", "FH↑", "VQ↑", "TM↑", "DINO-P↑", "PCK↑", "PSNR↑", "SSIM↑", "LPIPS↓", "Time (s)↓"],
    noteEn: "MoBack-Bench Task B (Background-Image-Conditioned Replacement). MoBack improves PSNR by +6.4 dB over the strongest baseline while MoBack-Turbo finishes in 48.34 s.",
    noteZh: "MoBack-Bench Task B（背景图条件替换）。相比最强基线 PSNR 提升 +6.4 dB，MoBack-Turbo 仅需 48.34 s。",
    rows: [
      ["FlowPortal", "2.44", "2.20", "2.24", "2.46", "2.24", "0.3813", "52.92", "15.23", "0.4548", "0.4288", "141.28"],
      ["MiniMax-H3", "2.96", "3.20", "3.10", "3.30", "2.84", "0.5750", "65.04", "14.24", "0.3961", "0.5255", "686.80"],
      ["Kiwi-Edit", "2.48", "2.86", "2.66", "2.64", "3.00", "0.7230", "86.97", "11.58", "0.3272", "0.7080", "<span class='best'>48.32</span>"],
      ["Bernini", "3.44", "2.66", "2.96", "2.94", "3.08", "0.6583", "82.15", "17.33", "0.4616", "0.2821", "3768.32"],
      ["MoBack-Base (Ours)", "<span class='second'>3.82</span>", "<span class='second'>3.72</span>", "<span class='second'>3.32</span>", "<span class='second'>3.68</span>", "<span class='second'>3.84</span>", "<span class='second'>0.8068</span>", "<span class='best'>93.50</span>", "<span class='second'>23.73</span>", "<span class='best'>0.7829</span>", "<span class='second'>0.1287</span>", "659.85"],
      ["MoBack-Turbo (Ours)", "<span class='best'>3.84</span>", "<span class='best'>3.84</span>", "<span class='best'>3.52</span>", "<span class='best'>3.86</span>", "<span class='best'>3.86</span>", "<span class='best'>0.8120</span>", "<span class='second'>93.12</span>", "<span class='best'>23.76</span>", "<span class='second'>0.7790</span>", "<span class='best'>0.1237</span>", "<span class='second'>48.34</span>"]
    ]
  },
  task_c: {
    labelEn: "MoBack-Bench · Task C",
    labelZh: "MoBack-Bench · Task C",
    highlights: [
      {
        tone: "blue",
        val: "27.92 dB",
        tagEn: "+6.21 dB PSNR Lead",
        tagZh: "PSNR 领先 +6.21 dB",
        descEn: "Subframe anchors (<em>E</em><sub>s</sub>) deliver 0.8641 SSIM and 0.0917 LPIPS propagation.",
        descZh: "子帧锚点（<em>E</em><sub>s</sub>）带来 0.8641 SSIM 与 0.0917 LPIPS 的精准传播。"
      },
      {
        tone: "orange",
        val: "11 / 11 Top",
        valZh: "11 / 11 全包揽",
        tagEn: "Clean Sweep (Base + Turbo)",
        tagZh: "全部 11 项指标包揽前二",
        descEn: "MoBack-Base and MoBack-Turbo hold both #1 and #2 across every single column.",
        descZh: "MoBack-Base 与 MoBack-Turbo 在全部 11 项质量与速度指标上包揽前二。"
      },
      {
        tone: "blue",
        val: "48.39s",
        tagEn: "#1 Fastest · 78× vs. Bernini",
        tagZh: "全场最快 · 提速 78×",
        descEn: "8.8× faster than ID-V2V (428s) and 78× faster than Bernini (3789s).",
        descZh: "比 ID-V2V（428s）快 8.8×，比 Bernini（3789s）快 78×。"
      }
    ],
    headers: ["Method", "CA↑", "FP↑", "FH↑", "VQ↑", "TM↑", "DINO-P↑", "PCK↑", "PSNR↑", "SSIM↑", "LPIPS↓", "Time (s)↓"],
    noteEn: "MoBack-Bench Task C (Reference-Frame-Guided Replacement). MoBack improves PSNR by +6.2 dB over the strongest baseline while MoBack-Turbo finishes in 48.39 s.",
    noteZh: "MoBack-Bench Task C（参考编辑帧引导替换）。相比最强基线 PSNR 提升 +6.2 dB，MoBack-Turbo 耗时仅 48.39 s。",
    rows: [
      ["MiniMax-H3", "3.52", "3.43", "3.42", "3.36", "3.29", "0.7456", "79.99", "19.98", "0.6056", "0.2675", "678.64"],
      ["ID-V2V", "3.85", "<span class='second'>3.82</span>", "3.65", "3.69", "3.72", "0.8592", "92.35", "21.09", "0.6785", "0.2135", "428.14"],
      ["Bernini", "3.83", "3.57", "3.61", "3.51", "3.67", "0.7962", "82.78", "21.71", "0.6734", "0.1854", "3789.84"],
      ["MoBack-Base (Ours)", "<span class='best'>3.94</span>", "<span class='best'>3.93</span>", "<span class='second'>3.79</span>", "<span class='second'>3.80</span>", "<span class='best'>3.93</span>", "<span class='best'>0.8655</span>", "<span class='second'>94.52</span>", "<span class='second'>27.87</span>", "<span class='second'>0.8613</span>", "<span class='second'>0.0920</span>", "<span class='second'>340.71</span>"],
      ["MoBack-Turbo (Ours)", "<span class='second'>3.91</span>", "<span class='best'>3.93</span>", "<span class='best'>3.81</span>", "<span class='best'>3.83</span>", "<span class='second'>3.91</span>", "<span class='second'>0.8652</span>", "<span class='best'>94.83</span>", "<span class='best'>27.92</span>", "<span class='best'>0.8641</span>", "<span class='best'>0.0917</span>", "<span class='best'>48.39</span>"]
    ]
  },
  openve: {
    labelEn: "OpenVE-Bench (59)",
    labelZh: "OpenVE-Bench (59)",
    highlights: [
      {
        tone: "orange",
        val: "3.84",
        tagEn: "#1 Overall Score",
        tagZh: "综合总分第一",
        descEn: "MoBack-Turbo ranks #1 overall across all 59 OpenVE-Bench replacement clips.",
        descZh: "在 59 例 OpenVE-Bench 背景替换测试集上综合得分排名第一。"
      },
      {
        tone: "blue",
        val: "3.78",
        tagEn: "#1 Visual Quality & Cons",
        tagZh: "画质与一致性双冠",
        descEn: "Highest VQ (3.78 Turbo) and highest Consistency (3.78 Base) on unseen web videos.",
        descZh: "在开放域视频上同时取得最高画质（3.78）与最高一致性（3.78）。"
      },
      {
        tone: "orange",
        val: "Zero-Shot",
        valZh: "零样本泛化",
        tagEn: "Out-of-Domain Generalization",
        tagZh: "强跨域泛化能力",
        descEn: "Outperforms commercial systems without fine-tuning on OpenVE-Bench.",
        descZh: "无需针对 OpenVE 微调，零样本表现超越多款商业与开源方案。"
      }
    ],
    headers: ["Method", "Ins↑", "Cons↑", "VQ↑", "Overall↑"],
    noteEn: "Background replacement subset on OpenVE-Bench (59 samples). Ins, Cons, and VQ are scored from 1 to 5, and Overall is their mean.",
    noteZh: "OpenVE-Bench 背景替换子集（59 例样本）评测结果，Ins、Cons、VQ 满分为 5 分，Overall 为三项均值。",
    rows: [
      ["Sparkle", "3.61", "3.29", "3.31", "3.40"],
      ["FlowPortal", "1.92", "1.86", "1.86", "1.88"],
      ["MiniMax-H3", "3.63", "3.39", "3.41", "3.47"],
      ["Kiwi-Edit", "3.22", "3.10", "3.10", "3.14"],
      ["Editto (Ditto)", "1.66", "1.63", "1.63", "1.64"],
      ["Bernini", "<span class='best'>4.08</span>", "3.68", "3.64", "3.80"],
      ["MoBack-Base (Ours)", "3.90", "<span class='best'>3.78</span>", "<span class='second'>3.75</span>", "<span class='second'>3.81</span>"],
      ["MoBack-Turbo (Ours)", "<span class='second'>3.97</span>", "<span class='second'>3.76</span>", "<span class='best'>3.78</span>", "<span class='best'>3.84</span>"]
    ]
  }
};

const I18N = {
  en: {
    "footage": "Opening footage from Mixkit ↗",
    "abstract.label": "Read the abstract",
    "nav.overview": "Research",
    "nav.gallery": "Gallery",
    "nav.method": "Method",
    "nav.dataset": "Dataset",
    "nav.benchmarks": "Benchmarks",
    "nav.cite": "Cite",

    "take.tagline": "MoBack-Turbo replaces backgrounds and relights subjects in four steps without masks. Guide it with text, photos or keyframes. Code and weights are public.",
    "take.copy": "Copy prompt",
    "take.start": "Get started",
    "take.before": "Original",
    "take.error": "Unable to load the clip. Try a different scene or watch the film below.",
    "hero.title": "Project film",
    "hero.institutions": "Affiliations & contributions",
    "overview.turbo": "Watch the 75-second showcase spanning film scenes, text prompts, background photos, edited keyframes, and side-by-side method comparisons. Use the chapters below to jump straight to any mode.",
    "hero.notes": "* Equal contribution · ‡ Project leader · † Corresponding author",

    "cta.watchFilm": "Watch film",
    "cta.paper": "Paper",
    "cta.hf": "Hugging Face",
    "cta.modelscope": "ModelScope",

    "cinema.unmute": "Enable Sound",

    "strip.modes.kicker": "Unified Paradigm",
    "strip.psnr.kicker": "Task B Fidelity",
    "strip.speed.kicker": "MoBack-Turbo",
    "strip.data.kicker": "MoBack-100K",
    "strip.modes": "Text · BG Image · Keyframes in One Model",
    "strip.psnr": "PSNR Gain over Strongest Baseline",
    "strip.speed": "14–78× Faster Inference (49f 720p, H200)",
    "strip.data": "Curated Source–Target Training Pairs",

    "sec.overview": "Research",
    "sec.gallery": "Gallery",
    "sec.method": "Methodology",
    "sec.dataset": "Dataset",
    "sec.benchmarks": "Benchmarks",
    "sec.cite": "Reference",

    "overview.title": "Behind MoBack",
    "abstract.body": "Video background replacement is an essential task in post-production, film, and animation, yet most existing methods handle only a single conditioning modality or rely on brittle pre-processing pipelines. <strong>MoBack</strong> unifies textual instructions (Task A), background reference images (Task B), and edited reference frames (Task C) in a single end-to-end model while faithfully preserving foreground performance. We adopt a Multi-modal Large Language Model (Qwen3-VL) aligned with a text-to-video Diffusion Transformer (Wan DiT) via multi-task pre-training and vision-based knowledge distillation from umT5, and introduce learnable reference type (<em>E</em><sub>r</sub>) and subframe anchor (<em>E</em><sub>s</sub>) embeddings for precise spatial and temporal control. Built upon MoBack-100K (105,191 pairs), MoBack and its accelerated variant MoBack-Turbo establish strong results across MoBack-Bench and OpenVE-Bench.",

    "taskA.title": "Text prompts",
    "taskA.desc": "Synthesizes dynamic environments, atmosphere, and physically plausible foreground relighting directly from natural-language prompts—no external matting required.",
    "taskA.io": "Source Video + Text Instruction",
    "taskB.title": "Background images",
    "taskB.desc": "Grounds foreground subjects into 1–3 target background photographs with coherent camera perspective, ambient lighting, and contact shadows.",
    "taskB.io": "Source Video + Instruction + 1–3 BG Images",
    "taskC.title": "Edited keyframes",
    "taskC.desc": "Propagates 1–3 edited full frames cleanly across the shot via learnable subframe anchor embeddings inside compressed VAE temporal groups.",
    "taskC.io": "Source Video + Instruction + 1–3 Edited Frames",

    "ui.enlarge": "Enlarge figure",
    "ui.fit": "Fit",
    "ui.copy": "Copy",
    "ui.copied": "Copied",
    "ui.prompt": "Prompt",
    "ui.viewDemos": "Demos",
    "ui.playing": "Now Playing",

    "fig1.cap": "<strong>Figure 1.</strong> MoBack unifies video background replacement across Task A (text), Task B (background image), and Task C (edited reference frames) inside one end-to-end model—preserving foreground identity and motion while adapting illumination to the target scene.",
    "fig2.cap": "<strong>Figure 2.</strong> <strong>(a) Overview:</strong> Qwen3-VL interacts with learnable queries and an MLP connector to condition Wan DiT via cross-attention, while reference, source, and target latents are concatenated with frame-aligned 3D RoPE. <strong>(b) Vision-based KD:</strong> Aligns MLLM queries with the frozen umT5 velocity field. <strong>(c) Reference embeddings:</strong> Adds <em>E</em><sub>r</sub> and <em>E</em><sub>s</sub> to reference tokens.",
    "fig3.cap": "<strong>Figure 3.</strong> Composition of <strong>MoBack-100K</strong> across Unreal Engine renderings (30,875), real production pairs (3,844), and semi-synthetic pairs (70,472), spanning diverse camera motions and lighting attributes.",
    "fig4.cap": "<strong>Figure 4.</strong> Qualitative comparisons on MoBack-Bench for Task A (top), Task B (middle), and Task C (bottom), illustrating coherent foreground relighting and accurate reference propagation.",

    "gallery.title": "More ways to direct a scene",
    "gallery.desc": "Compare text prompts, background images and edited keyframes on real footage.",
    "gallery.viewTheater": "Focus",
    "gallery.viewStack": "All 3",
    "gallery.fullPrompt": "Full conditioning prompt",

    "method.title": "Model architecture",
    "method.desc": "Bridging Qwen3-VL multimodal reasoning with Wan DiT via two-stage alignment, reference embeddings, and MoBack-Turbo distillation.",
    "step1.tag": "Stage 1 · MLLM–DiT Alignment",
    "step1.title": "Multi-Task Pre-training & Vision KD",
    "step1.desc": "Trains Qwen3-VL LoRA adapters, learnable queries, and a 2-layer MLP connector across T2V, T2I, and reconstruction, then distills from frozen umT5 via velocity matching.",
    "step2.tag": "Stage 2 · Fine Controllability",
    "step2.title": "Reference Type & Subframe Anchors",
    "step2.desc": "Concatenates reference, source, and target latents with frame-aligned 3D RoPE, adding learnable <em>E</em><sub>r</sub> (background vs. edited frame) and <em>E</em><sub>s</sub> (exact subframe offset inside VAE groups).",
    "step3.tag": "MoBack-Turbo · Acceleration",
    "step3.title": "VSA & Phased Expert Distillation",
    "step3.desc": "Combines Video Sparse Attention (VSA), phased distribution-matching distillation across dual high/low-noise Wan experts, and custom Triton kernels for 14×–78× speedup.",

    "t2v.kicker": "Stage-1 Alignment Verification · VBench",
    "t2v.title": "Vision-Based Knowledge Distillation Ablation",
    "t2v.desc": "Before Stage-2 background replacement training, velocity-matching KD from umT5 aligns Qwen3-VL with the frozen Wan DiT—restoring multi-object composition and spatial grounding.",

    "dataset.title": "MoBack-100K & MoBack-Bench",
    "dataset.desc": "105,191 curated source–target video pairs integrating Unreal Engine renderings, real green/blue-screen production shots, and semi-synthetic film clips.",
    "kpi.pairs": "Total Source–Target Pairs",
    "kpi.taskb": "Task B Pairs (+BG Image)",
    "kpi.sourcesVal": "3 Sources",
    "kpi.sources": "UE · Real Production · Semi-Synthetic",
    "kpi.bench": "MoBack-Bench Test Pairs",
    "kpi.semi": "Semi-Synthetic · 70,472 (67.0%)",
    "kpi.ue": "Unreal Engine · 30,875 (29.3%)",
    "kpi.real": "Real Production · 3,844 (3.7%)",

    "eval.title": "How MoBack compares",
    "eval.desc": "Evaluated against recent academic and commercial video editing models on MoBack-Bench and OpenVE-Bench.",
    "eval.glossaryBtn": "Metric Legend",
    "eval.glossaryBody": "<span><strong>CA</strong> Condition Alignment</span><span><strong>FP</strong> Foreground Preservation</span><span><strong>FH</strong> Foreground Harmonization</span><span><strong>VQ</strong> Visual Quality</span><span><strong>TM</strong> Temporal Motion</span><span><strong>DINO-P</strong> Foreground Identity</span><span><strong>PCK</strong> Pose Keypoint Accuracy</span><span><strong>Ins / Cons</strong> Instruction &amp; Consistency</span>",

    "base.kicker": "Multi-Method Video Matrix",
    "base.title": "Side-by-Side Video Comparisons vs. Baselines",
    "base.desc": "Direct dynamic comparison of MoBack-Base and MoBack-Turbo against commercial and academic baselines on MoBack-Bench and OpenVE-Bench.",

    "cite.title": "Cite MoBack",
    "cite.desc": "If MoBack is useful in your research or production workflow, please consider citing our work.",

    "footer.tag": "End-to-End Video Background Replacement with Versatile Guidance",
    "footer.license": "Code licensed under the <a href=\"https://www.apache.org/licenses/LICENSE-2.0\" target=\"_blank\" rel=\"noopener\">Apache License 2.0</a> · Built upon Wan, VideoX-Fun, LightX2V, and FastVideo.",
    "footer.top": "Back to top ↑"
  },
  zh: {
    "footage": "首屏素材来自 Mixkit ↗",
    "abstract.label": "展开论文摘要",
    "nav.overview": "研究",
    "nav.gallery": "案例",
    "nav.method": "方法",
    "nav.dataset": "数据集",
    "nav.benchmarks": "评测对比",
    "nav.cite": "引用",

    "take.tagline": "用文字、背景图或关键帧引导 MoBack-Turbo，四步完成视频换景和主体重打光，无需手绘蒙版。推理代码已开源，模型权重可下载。",
    "take.copy": "复制提示词",
    "take.start": "开始使用",
    "take.before": "原片",
    "take.error": "视频加载失败，请切换镜头或观看下方完整演示。",
    "hero.title": "项目宣传片",
    "hero.institutions": "作者单位与贡献",
    "overview.turbo": "75 秒完整呈现 MoBack 在电影片段、文字引导、背景参考图、关键帧传播、方法对比与一镜多境中的综合表现。点击下方章节可直接跳转。",
    "hero.notes": "* 共同第一作者 · ‡ 项目负责人 · † 通讯作者",

    "cta.watchFilm": "观看短片",
    "cta.paper": "论文",
    "cta.hf": "模型 (Hugging Face)",
    "cta.modelscope": "模型 (ModelScope)",

    "cinema.unmute": "开启声音",

    "strip.modes.kicker": "统一范式",
    "strip.psnr.kicker": "Task B 保真度",
    "strip.speed.kicker": "MoBack-Turbo",
    "strip.data.kicker": "MoBack-100K",
    "strip.modes": "文本 · 背景参考图 · 编辑关键帧三合一",
    "strip.psnr": "相比最强基线的 PSNR 领先幅度",
    "strip.speed": "14–78× 极速推理（49 帧 720p，H200）",
    "strip.data": "精选高质量源-目标视频对总量",

    "sec.overview": "研究",
    "sec.gallery": "案例",
    "sec.method": "方法架构",
    "sec.dataset": "数据集",
    "sec.benchmarks": "基准评测",
    "sec.cite": "文献",

    "overview.title": "MoBack 背后的研究",
    "abstract.body": "视频背景替换在影视后期与动画制作中至关重要，但现有方法往往只支持单一条件输入或依赖脆弱的预处理管线。<strong>MoBack</strong> 在单一端到端模型中统一支持文本指令（Task A）、背景参考图（Task B）与编辑关键帧（Task C），并充分保留前景表演与运动。我们通过多任务预训练与基于 umT5 的视觉知识蒸馏，将多模态大模型（Qwen3-VL）与视频扩散 Transformer（Wan DiT）对齐，并在参考图 token 上引入可学习的参考类型嵌入（<em>E</em><sub>r</sub>）与子帧锚点嵌入（<em>E</em><sub>s</sub>），实现精准的时空控制。基于构建的 105,191 对 MoBack-100K 数据集，MoBack 及其高效推理版本 MoBack-Turbo 在 MoBack-Bench 和 OpenVE-Bench 上均取得领先效果。",

    "taskA.title": "文本指令",
    "taskA.desc": "直接根据自然语言指令生成动态新场景、环境氛围与符合物理规律的前景重打光，无需任何外部抠像掩码。",
    "taskA.io": "源视频 + 文本指令",
    "taskB.title": "背景参考图",
    "taskB.desc": "将前景人物自然融入 1–3 张目标背景照片，精准还原空间透视、环境光照与地面接触投影。",
    "taskB.io": "源视频 + 指令 + 1–3 张背景图",
    "taskC.title": "编辑关键帧",
    "taskC.desc": "利用压缩 VAE 时序组内的可学习子帧锚点嵌入，将 1–3 帧编辑完整帧稳定传播至全片镜头。",
    "taskC.io": "源视频 + 指令 + 1–3 张编辑帧",

    "ui.enlarge": "放大查看",
    "ui.fit": "适应窗口",
    "ui.copy": "复制",
    "ui.copied": "已复制",
    "ui.prompt": "指令",
    "ui.viewDemos": "查看效果",
    "ui.playing": "正在播放",

    "fig1.cap": "<strong>图 1.</strong> MoBack 在单一端到端模型中统一支持 Task A（文本指令）、Task B（背景参考图）与 Task C（编辑参考帧）三类视频背景替换任务，在完整保留前景身份与表演动作的同时自适应重打光。",
    "fig2.cap": "<strong>图 2.</strong> <strong>(a) 整体架构：</strong>Qwen3-VL 经可学习查询与 MLP 连接器通过交叉注意力引导 Wan DiT，同时参考图、源视频与目标视频潜变量沿帧维拼接并配以帧对齐 3D RoPE。<strong>(b) 视觉知识蒸馏：</strong>将 MLLM 查询对齐至冻结的 umT5 速度场。<strong>(c) 参考图嵌入：</strong>为参考 token 引入 <em>E</em><sub>r</sub> 与 <em>E</em><sub>s</sub>。",
    "fig3.cap": "<strong>图 3.</strong> <strong>MoBack-100K</strong> 数据集构成：包含虚幻引擎渲染（30,875 对）、真实影视绿/蓝幕实拍（3,844 对）与半合成影视片段（70,472 对），覆盖丰富的运镜运动与光照属性。",
    "fig4.cap": "<strong>图 4.</strong> MoBack-Bench 上的定性对比（上：Task A，中：Task B，下：Task C），展示洁净的色键替换、自然的前景重打光与精准的关键帧跨帧传播。",

    "gallery.title": "三种方式，控制同一镜头",
    "gallery.desc": "从实拍片段中对比文本、背景图和编辑关键帧三种引导方式。",
    "gallery.viewTheater": "聚焦",
    "gallery.viewStack": "全部展开",
    "gallery.fullPrompt": "查看完整条件指令",

    "method.title": "模型架构",
    "method.desc": "通过两阶段对齐、参考图时空嵌入与 MoBack-Turbo 稀疏蒸馏，将 Qwen3-VL 多模态推理与 Wan DiT 深度融合。",
    "step1.tag": "第一阶段 · MLLM–DiT 对齐",
    "step1.title": "多任务预训练与视觉知识蒸馏",
    "step1.desc": "在文生视频、文生图与重建任务上训练 Qwen3-VL LoRA、可学习查询与双层 MLP 连接器，并通过速度场匹配从冻结 umT5 进行视觉蒸馏。",
    "step2.tag": "第二阶段 · 精细可控",
    "step2.title": "参考类型嵌入与子帧锚点嵌入",
    "step2.desc": "通过帧对齐 3D RoPE 拼接参考图、源视频与目标潜变量，引入可学习 <em>E</em><sub>r</sub>（区分背景图与编辑帧）及 <em>E</em><sub>s</sub>（精确定位 VAE 压缩组内的像素帧位置）。",
    "step3.tag": "MoBack-Turbo · 极速生成",
    "step3.title": "VSA 稀疏注意力与分阶段专家蒸馏",
    "step3.desc": "融合视频稀疏注意力（VSA）、面向高/低噪双专家的分阶段分布匹配蒸馏及定制 Triton 算子，实现 14×–78× 推理加速。",

    "t2v.kicker": "第一阶段对齐验证 · VBench",
    "t2v.title": "视觉知识蒸馏消融验证",
    "t2v.desc": "进入第二阶段背景替换训练前，基于 umT5 的速度场知识蒸馏将 Qwen3-VL 与冻结 Wan DiT 精准对齐，恢复多主体组合语义与空间关系理解。",

    "dataset.title": "MoBack-100K 与 MoBack-Bench",
    "dataset.desc": "由虚幻引擎渲染、真实绿/蓝幕影视实拍与半合成影视片段共同构建的 105,191 对高质量源-目标视频数据。",
    "kpi.pairs": "源-目标视频对总量",
    "kpi.taskb": "Task B 含背景图样本对",
    "kpi.sourcesVal": "3 大来源",
    "kpi.sources": "虚幻引擎 · 影视实拍 · 半合成",
    "kpi.bench": "MoBack-Bench 评测集",
    "kpi.semi": "半合成影视 · 70,472（67.0%）",
    "kpi.ue": "虚幻引擎 · 30,875（29.3%）",
    "kpi.real": "影视实拍 · 3,844（3.7%）",

    "eval.title": "模型表现对比",
    "eval.desc": "在 MoBack-Bench 与 OpenVE-Bench 上与近期主流学术及商业视频编辑系统进行系统对比。",
    "eval.glossaryBtn": "指标说明",
    "eval.glossaryBody": "<span><strong>CA</strong> 条件对齐度</span><span><strong>FP</strong> 前景保真度</span><span><strong>FH</strong> 前景融合与光照和谐度</span><span><strong>VQ</strong> 视觉画质</span><span><strong>TM</strong> 时序运动一致性</span><span><strong>DINO-P</strong> 前景主体特征相似度</span><span><strong>PCK</strong> 姿态关键点准确率</span><span><strong>Ins / Cons</strong> 指令遵循与一致性</span>",

    "base.kicker": "多方法同屏视频矩阵",
    "base.title": "与基线方法的同屏视频对比",
    "base.desc": "在 MoBack-Bench 与 OpenVE-Bench 上直观对比 MoBack-Base、MoBack-Turbo 与多款商业及学术基线方法的动态表现。",

    "cite.title": "引用 MoBack",
    "cite.desc": "如果 MoBack 对您的研究或影视制作流程有所帮助，欢迎引用本工作。",

    "footer.tag": "支持多模态灵活引导的端到端视频背景替换模型",
    "footer.license": "代码采用 <a href=\"https://www.apache.org/licenses/LICENSE-2.0\" target=\"_blank\" rel=\"noopener\">Apache License 2.0</a> 开源协议 · 基于 Wan、VideoX-Fun、LightX2V 与 FastVideo 构建。",
    "footer.top": "返回顶部 ↑"
  }
};

/* ==========================================================================
   State & Helpers
   ========================================================================== */

const state = {
  lang: "en",
  promoPausedByUser: false,
  galleryGroup: "film",
  galleryIndex: 0,
  galleryView: "theater",
  stagePausedByUser: false,
  stageRate: 1,
  t2vIndex: 0,
  t2vRate: 1,
  tableKey: "task_a",
  baselineIndex: 0,
  baselineRate: 1
};

const MEDIA_VER = "?v=2";
function mediaUrl(path) { return path + MEDIA_VER; }

let videoObserver = null;

function safeGet(k) { try { return localStorage.getItem(k); } catch { return null; } }
function safeSet(k, v) { try { localStorage.setItem(k, v); } catch {} }

function formatTime(sec) {
  const s = Math.max(0, Math.floor(sec || 0));
  return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
}

function t(key) {
  return (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;
}

function renderColBarHTML(labels) {
  return labels
    .map((lbl) => {
      let cls = "col-cell";
      if (lbl === "MoBack-Turbo") cls += " is-turbo";
      else if (lbl === "MoBack-Base") cls += " is-base";
      else if (lbl === "MoBack" || lbl.includes("w/ KD")) cls += " is-ours";
      return `<span class="${cls}">${lbl}</span>`;
    })
    .join("");
}

/* ==========================================================================
   Auto-Loop Video Observer
   ========================================================================== */

function initVideoObserver() {
  if (!("IntersectionObserver" in window)) return;
  videoObserver = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        const v = entry.target;
        if (entry.isIntersecting) {
          if (v.id === "stageVideo" && state.stagePausedByUser) return;
          if (v.src || v.querySelector("source")) v.play().catch(() => {});
        } else if (!v.paused) {
          v.pause();
        }
      });
    },
    { threshold: 0.25 }
  );
  document.querySelectorAll(".auto-loop-video").forEach((v) => videoObserver.observe(v));
}

function playIfVisible(videoEl) {
  if (!videoEl) return;
  if (videoEl.id === "stageVideo" && state.stagePausedByUser) return;
  const r = videoEl.getBoundingClientRect();
  if (r.bottom > 0 && r.top < window.innerHeight) videoEl.play().catch(() => {});
}

/* ==========================================================================
   Bilingual copy
   ========================================================================== */

function applyLanguage() {
  document.documentElement.lang = state.lang === "zh" ? "zh-CN" : "en";
  document.getElementById("langToggle").textContent = state.lang === "en" ? "中文" : "EN";

  document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
  document.querySelectorAll("[data-i18n-html]").forEach((el) => { el.innerHTML = t(el.dataset.i18nHtml); });

  document.dispatchEvent(new Event("moback-language"));
  renderChapters();
  renderGalleryTabs();
  renderGalleryContent();
  renderT2V();
  renderTableTabs();
  renderTable();
  renderBaselines();
}

/* ==========================================================================
   Full-Bleed Hero Cinema Controller
   ========================================================================== */

function renderChapters() {
  const row = document.getElementById("chapterRow");
  const vid = document.getElementById("promoVideo");
  row.innerHTML = "";
  CHAPTERS.forEach((ch, idx) => {
    const btn = document.createElement("button");
    btn.className = "chapter-btn";
    btn.type = "button";
    btn.dataset.time = String(ch.t);
    btn.setAttribute("aria-current", String(idx === 0));
    btn.innerHTML = `<span class="ch-ts">${ch.ts}</span><span>${state.lang === "zh" ? ch.zh : ch.en}</span>`;
    btn.addEventListener("click", () => {
      state.promoPausedByUser = false;
      vid.currentTime = ch.t;
      vid.play().catch(() => {});
      updateChapterHighlight(ch.t);
    });
    row.appendChild(btn);
  });
  updateChapterHighlight(vid.currentTime || 0);
}

function updateChapterHighlight(currentSec) {
  let activeTime = 0;
  for (const ch of CHAPTERS) {
    if (currentSec >= ch.t - 0.35) activeTime = ch.t;
  }
  document.querySelectorAll(".chapter-btn").forEach((b) => {
    b.setAttribute("aria-current", String(Number(b.dataset.time) === activeTime));
  });
}

function setupHeroCinema() {
  const heroCinema = document.getElementById("promo-demo");
  const vid = document.getElementById("promoVideo");
  const watchSoundBtn = document.getElementById("watchSoundBtn");
  const soundPill = document.getElementById("promoSoundPill");
  const playBtn = document.getElementById("promoPlayBtn");
  const muteBtn = document.getElementById("promoMuteBtn");
  const fsBtn = document.getElementById("promoFsBtn");
  const timeEl = document.getElementById("promoTime");
  const scrubber = document.getElementById("promoScrubber");
  const fill = document.getElementById("promoFill");
  const ticks = document.getElementById("promoTicks");

  const TOTAL_FALLBACK = 75;

  ticks.innerHTML = "";
  CHAPTERS.slice(1).forEach((ch) => {
    const tick = document.createElement("span");
    tick.className = "scrubber-tick";
    tick.style.left = `${(ch.t / TOTAL_FALLBACK) * 100}%`;
    ticks.appendChild(tick);
  });

  const syncButtons = () => {
    playBtn.classList.toggle("is-playing", !vid.paused && !vid.ended);
    muteBtn.classList.toggle("is-muted", vid.muted);
    if (soundPill) soundPill.classList.toggle("is-hidden", !vid.muted);
  };

  const syncProgress = () => {
    const dur = vid.duration || TOTAL_FALLBACK;
    const cur = vid.currentTime || 0;
    fill.style.width = `${Math.min(100, Math.max(0, (cur / dur) * 100))}%`;
    scrubber.setAttribute("aria-valuemax", String(Math.round(dur)));
    scrubber.setAttribute("aria-valuenow", String(Math.round(cur)));
    timeEl.textContent = `${formatTime(cur)} / ${formatTime(dur)}`;
    updateChapterHighlight(cur);
  };

  if (watchSoundBtn) {
    watchSoundBtn.addEventListener("click", () => {
      heroCinema.scrollIntoView({ behavior: "smooth", block: "center" });
      state.promoPausedByUser = false;
      vid.muted = false;
      vid.currentTime = 0;
      vid.play().catch(() => {});
      syncButtons();
    });
  }

  if (soundPill) {
    soundPill.addEventListener("click", () => {
      state.promoPausedByUser = false;
      vid.muted = false;
      vid.play().catch(() => {});
      syncButtons();
    });
  }

  const togglePromoPlay = () => {
    if (vid.paused || vid.ended) {
      state.promoPausedByUser = false;
      vid.play().catch(() => {});
    } else {
      state.promoPausedByUser = true;
      vid.pause();
    }
  };

  vid.addEventListener("click", togglePromoPlay);
  playBtn.addEventListener("click", togglePromoPlay);

  muteBtn.addEventListener("click", () => {
    vid.muted = !vid.muted;
    syncButtons();
  });

  fsBtn.addEventListener("click", () => {
    if (document.fullscreenElement) {
      document.exitFullscreen().catch(() => {});
    } else if (heroCinema.requestFullscreen) {
      heroCinema.requestFullscreen().catch(() => {});
    } else if (vid.webkitEnterFullscreen) {
      vid.webkitEnterFullscreen();
    }
  });

  const seekAtClientX = (clientX) => {
    const rect = scrubber.getBoundingClientRect();
    const ratio = Math.min(1, Math.max(0, (clientX - rect.left) / rect.width));
    vid.currentTime = ratio * (vid.duration || TOTAL_FALLBACK);
    syncProgress();
  };

  let dragging = false;
  scrubber.addEventListener("pointerdown", (e) => {
    dragging = true;
    scrubber.setPointerCapture(e.pointerId);
    seekAtClientX(e.clientX);
  });
  scrubber.addEventListener("pointermove", (e) => { if (dragging) seekAtClientX(e.clientX); });
  scrubber.addEventListener("pointerup", () => { dragging = false; });
  scrubber.addEventListener("keydown", (e) => {
    const dur = vid.duration || TOTAL_FALLBACK;
    if (e.key === "ArrowRight") { vid.currentTime = Math.min(dur, vid.currentTime + 5); syncProgress(); }
    if (e.key === "ArrowLeft") { vid.currentTime = Math.max(0, vid.currentTime - 5); syncProgress(); }
  });

  vid.addEventListener("loadedmetadata", syncProgress);
  vid.addEventListener("timeupdate", syncProgress);
  vid.addEventListener("play", syncButtons);
  vid.addEventListener("pause", syncButtons);
  vid.addEventListener("volumechange", syncButtons);

  if ("IntersectionObserver" in window) {
    new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            if (!state.promoPausedByUser) vid.play().catch(() => {});
          } else if (!vid.paused) {
            vid.pause();
          }
        });
      },
      { threshold: 0.1 }
    ).observe(heroCinema);
  }

  syncButtons();
}

/* ==========================================================================
   Gallery (Focus + All-3 Stack with Crisp Retina Vector Headers)
   ========================================================================== */

function renderGalleryTabs() {
  const box = document.getElementById("galleryTabs");
  box.innerHTML = "";
  Object.entries(OUR_RESULTS).forEach(([key, grp]) => {
    const btn = document.createElement("button");
    btn.className = "line-tab";
    btn.type = "button";
    btn.setAttribute("role", "tab");
    btn.setAttribute("aria-selected", String(key === state.galleryGroup));
    btn.innerHTML = `<span class="tab-dot ${key}" aria-hidden="true"></span><span>${state.lang === "zh" ? grp.labelZh : grp.labelEn}</span>`;
    btn.addEventListener("click", () => {
      state.galleryGroup = key;
      state.galleryIndex = 0;
      state.stagePausedByUser = false;
      renderGalleryTabs();
      renderGalleryContent();
    });
    box.appendChild(btn);
  });
}

function renderGalleryContent() {
  const theaterEl = document.getElementById("galleryTheater");
  const stackEl = document.getElementById("galleryStack");
  const isStack = state.galleryView === "stack";

  theaterEl.hidden = isStack;
  stackEl.hidden = !isStack;
  document.getElementById("viewTheaterBtn").classList.toggle("active", !isStack);
  document.getElementById("viewStackBtn").classList.toggle("active", isStack);

  if (isStack) {
    const v = document.getElementById("stageVideo");
    if (!v.paused) v.pause();
    renderGalleryStack();
  } else {
    stackEl.innerHTML = "";
    renderGalleryTheater();
  }
}

function renderGalleryTheater() {
  const grp = OUR_RESULTS[state.galleryGroup];
  const item = grp.items[state.galleryIndex];
  const vid = document.getElementById("stageVideo");
  const fit = document.getElementById("stageMediaFit");
  const colHeader = document.getElementById("stageColHeader");

  const cols = state.lang === "zh" ? item.colsZh : item.colsEn;
  fit.classList.toggle("narrow-fit", Boolean(item.narrowFit));
  colHeader.className = `col-bar col-bar-top cols-${cols.length}`;
  colHeader.innerHTML = renderColBarHTML(cols);

  document.getElementById("stagePromptLine").textContent =
    state.lang === "zh" ? item.promptShortZh : item.promptShortEn;

  vid.pause();
  vid.poster = mediaUrl(item.poster);
  vid.src = mediaUrl(item.video);
  vid.playbackRate = state.stageRate;
  vid.load();
  vid.addEventListener("loadeddata", () => {
    vid.playbackRate = state.stageRate;
    playIfVisible(vid);
  }, { once: true });
  playIfVisible(vid);

  document.getElementById("stagePlayToggle").classList.toggle("is-paused", state.stagePausedByUser);

  const badge = document.getElementById("stageBadge");
  badge.className = `stage-tag mode-${state.galleryGroup}`;
  badge.textContent = `${state.lang === "zh" ? grp.badgeZh : grp.badgeEn} · ${item.id}`;

  document.getElementById("stageIndexBadge").textContent =
    `${String(state.galleryIndex + 1).padStart(2, "0")} / ${String(grp.items.length).padStart(2, "0")}`;
  document.getElementById("stageTitle").textContent = state.lang === "zh" ? item.titleZh : item.titleEn;
  document.getElementById("stageTakeaway").textContent = state.lang === "zh" ? item.takeawayZh : item.takeawayEn;
  document.getElementById("stageFullPrompt").textContent = item.prompt;
  document.getElementById("stagePromptDetails").open = false;

  const grid = document.getElementById("thumbGrid");
  grid.innerHTML = "";
  grp.items.forEach((c, idx) => {
    const btn = document.createElement("button");
    btn.className = "strip-item";
    btn.type = "button";
    btn.setAttribute("role", "listitem");
    btn.setAttribute("aria-current", String(idx === state.galleryIndex));
    btn.innerHTML = `
      <div class="strip-thumb">
        <img src="${mediaUrl(c.poster)}" alt="${state.lang === "zh" ? c.titleZh : c.titleEn}" loading="lazy">
      </div>
      <div class="strip-meta">
        <div class="strip-meta-top">
          <span class="strip-id">${String(idx + 1).padStart(2, "0")} · ${c.id}</span>
          ${idx === state.galleryIndex ? `<span class="strip-live">${t("ui.playing")}</span>` : ""}
        </div>
        <span class="strip-title">${state.lang === "zh" ? c.titleZh : c.titleEn}</span>
      </div>
    `;
    btn.addEventListener("click", () => {
      state.galleryIndex = idx;
      state.stagePausedByUser = false;
      renderGalleryTheater();
    });
    grid.appendChild(btn);
  });
}

function renderGalleryStack() {
  const grp = OUR_RESULTS[state.galleryGroup];
  const stackEl = document.getElementById("galleryStack");
  stackEl.innerHTML = "";

  grp.items.forEach((item, idx) => {
    const cols = state.lang === "zh" ? item.colsZh : item.colsEn;
    const promptLine = state.lang === "zh" ? item.promptShortZh : item.promptShortEn;
    const row = document.createElement("article");
    row.innerHTML = `
      <div class="video-stage">
        <div class="stage-prompt-bar">
          <span class="prompt-label">${t("ui.prompt")}</span>
          <p class="prompt-text">${promptLine}</p>
        </div>
        <div class="stage-media-fit${item.narrowFit ? " narrow-fit" : ""}">
          <div class="col-bar col-bar-top cols-${cols.length}">${renderColBarHTML(cols)}</div>
          <video class="auto-loop-video clean-video" src="${mediaUrl(item.video)}" poster="${mediaUrl(item.poster)}" muted loop playsinline preload="metadata"></video>
        </div>
        <div class="stage-progress-track" aria-hidden="true"><span></span></div>
      </div>
      <div class="stack-row-meta">
        <h4>${state.lang === "zh" ? item.titleZh : item.titleEn}</h4>
        <span class="stage-tag mode-${state.galleryGroup}">${String(idx + 1).padStart(2, "0")} · ${item.id}</span>
        <p>${state.lang === "zh" ? item.takeawayZh : item.takeawayEn}</p>
      </div>
    `;
    stackEl.appendChild(row);
    const v = row.querySelector("video");
    const fill = row.querySelector(".stage-progress-track span");
    v.playbackRate = state.stageRate;
    v.addEventListener("click", () => (v.paused ? v.play().catch(() => {}) : v.pause()));
    if (fill) {
      const updateFill = () => {
        const dur = v.duration || 0;
        fill.style.width = dur > 0 ? `${Math.min(100, Math.max(0, (v.currentTime / dur) * 100))}%` : "0%";
      };
      v.addEventListener("timeupdate", updateFill);
      v.addEventListener("loadedmetadata", updateFill);
    }
    if (videoObserver) videoObserver.observe(v);
    playIfVisible(v);
  });
}

function setupGalleryControls() {
  const vid = document.getElementById("stageVideo");
  const playToggle = document.getElementById("stagePlayToggle");

  playToggle.addEventListener("click", () => {
    if (vid.paused) {
      state.stagePausedByUser = false;
      vid.play().catch(() => {});
      playToggle.classList.remove("is-paused");
    } else {
      state.stagePausedByUser = true;
      vid.pause();
      playToggle.classList.add("is-paused");
    }
  });
  vid.addEventListener("click", () => playToggle.click());

  document.getElementById("stagePrevBtn").addEventListener("click", () => {
    const len = OUR_RESULTS[state.galleryGroup].items.length;
    state.galleryIndex = (state.galleryIndex - 1 + len) % len;
    state.stagePausedByUser = false;
    renderGalleryTheater();
  });

  document.getElementById("stageNextBtn").addEventListener("click", () => {
    const len = OUR_RESULTS[state.galleryGroup].items.length;
    state.galleryIndex = (state.galleryIndex + 1) % len;
    state.stagePausedByUser = false;
    renderGalleryTheater();
  });

  document.getElementById("viewTheaterBtn").addEventListener("click", () => {
    state.galleryView = "theater";
    renderGalleryContent();
  });
  document.getElementById("viewStackBtn").addEventListener("click", () => {
    state.galleryView = "stack";
    renderGalleryContent();
  });
}

/* ==========================================================================
   Stage-1 T2V Verification
   ========================================================================== */

function renderT2V() {
  const pills = document.getElementById("t2vPills");
  pills.innerHTML = "";
  T2V_CASES.forEach((c, idx) => {
    const btn = document.createElement("button");
    btn.className = "pill-tab";
    btn.type = "button";
    btn.setAttribute("role", "tab");
    btn.setAttribute("aria-selected", String(idx === state.t2vIndex));
    btn.textContent = state.lang === "zh" ? c.labelZh : c.labelEn;
    btn.addEventListener("click", () => {
      state.t2vIndex = idx;
      renderT2V();
    });
    pills.appendChild(btn);
  });

  const t2vCols = state.lang === "zh"
    ? ["原生 umT5", "Multi w/o KD（无蒸馏）", "Multi w/ KD（我们）"]
    : ["Native umT5", "Multi w/o KD", "Multi w/ KD (Ours)"];
  document.getElementById("t2vColHeader").innerHTML = renderColBarHTML(t2vCols);

  const cur = T2V_CASES[state.t2vIndex];
  const vid = document.getElementById("t2vVideo");
  vid.pause();
  vid.poster = mediaUrl(cur.poster);
  vid.src = mediaUrl(cur.video);
  vid.playbackRate = state.t2vRate;
  vid.load();
  vid.addEventListener("loadeddata", () => {
    vid.playbackRate = state.t2vRate;
    playIfVisible(vid);
  }, { once: true });
  playIfVisible(vid);

  document.getElementById("t2vPrompt").textContent = cur.prompt;
  document.getElementById("t2vNote").textContent = state.lang === "zh" ? cur.noteZh : cur.noteEn;
}

/* ==========================================================================
   Benchmarks & Multi-Method Baselines
   ========================================================================== */

function renderTableTabs() {
  const box = document.getElementById("tableTabs");
  box.innerHTML = "";
  Object.entries(TABLES).forEach(([key, tbl]) => {
    const btn = document.createElement("button");
    btn.className = "line-tab";
    btn.type = "button";
    btn.setAttribute("role", "tab");
    btn.setAttribute("aria-selected", String(key === state.tableKey));
    btn.textContent = state.lang === "zh" ? tbl.labelZh : tbl.labelEn;
    btn.addEventListener("click", () => {
      state.tableKey = key;
      renderTableTabs();
      renderTable();
    });
    box.appendChild(btn);
  });
}

function renderTable() {
  const data = TABLES[state.tableKey];

  document.getElementById("benchHighlights").innerHTML = data.highlights
    .map(
      (h) => `
      <div class="adv-cell tone-${h.tone}">
        <div class="adv-head">
          <span class="adv-val">${state.lang === "zh" && h.valZh ? h.valZh : h.val}</span>
          <span class="adv-tag">${state.lang === "zh" ? h.tagZh : h.tagEn}</span>
        </div>
        <p>${state.lang === "zh" ? h.descZh : h.descEn}</p>
      </div>
    `
    )
    .join("");

  document.getElementById("benchHead").innerHTML =
    `<tr>${data.headers.map((h, i) => `<th>${i === 0 && state.lang === "zh" && h === "Method" ? "方法" : h}</th>`).join("")}</tr>`;
  let sawOurs = false;
  document.getElementById("benchBody").innerHTML = data.rows
    .map((r) => {
      const isOurs = r[0].includes("MoBack");
      const isTurbo = r[0].includes("Turbo");
      let cls = isTurbo ? "ours ours-turbo" : isOurs ? "ours" : "";
      if (isOurs && !sawOurs) {
        cls += " first-ours";
        sawOurs = true;
      }
      return `<tr class="${cls.trim()}">${r.map((c) => `<td>${c}</td>`).join("")}</tr>`;
    })
    .join("");
  document.getElementById("tableNote").textContent = state.lang === "zh" ? data.noteZh : data.noteEn;
}

function renderBaselines() {
  const pills = document.getElementById("basePills");
  pills.innerHTML = "";
  BASELINE_COMPARISONS.forEach((b, idx) => {
    const btn = document.createElement("button");
    btn.className = "pill-tab";
    btn.type = "button";
    btn.setAttribute("role", "tab");
    btn.setAttribute("aria-selected", String(idx === state.baselineIndex));
    btn.innerHTML = `<span>${b.id}</span><span class="pt-sub">${b.group}</span>`;
    btn.addEventListener("click", () => {
      state.baselineIndex = idx;
      renderBaselines();
    });
    pills.appendChild(btn);
  });

  const cur = BASELINE_COMPARISONS[state.baselineIndex];

  document.getElementById("basePromptLine").textContent =
    state.lang === "zh" ? cur.promptZh : cur.promptEn;

  const colTop = document.getElementById("baseColTop");
  colTop.className = `col-bar col-bar-top cols-${cur.colsTop.length}${cur.topPad ? " pad-4in5" : ""}`;
  colTop.innerHTML = renderColBarHTML(cur.colsTop);

  const colBottom = document.getElementById("baseColBottom");
  colBottom.className = `col-bar col-bar-bottom cols-${cur.colsBottom.length}${cur.bottomPad ? " pad-4in5" : ""}`;
  colBottom.innerHTML = renderColBarHTML(cur.colsBottom);

  const vid = document.getElementById("baseVideo");
  vid.pause();
  vid.poster = mediaUrl(cur.poster);
  vid.src = mediaUrl(cur.video);
  vid.playbackRate = state.baselineRate;
  vid.load();
  vid.addEventListener("loadeddata", () => {
    vid.playbackRate = state.baselineRate;
    playIfVisible(vid);
  }, { once: true });
  playIfVisible(vid);

  const tagEl = document.getElementById("baseMetaTag");
  tagEl.className = `stage-tag ${cur.group === "Task C" ? "mode-task_c" : cur.group === "OpenVE" ? "mode-task_b" : ""}`;
  tagEl.textContent = `${cur.tag} · ${cur.id}`;

  document.getElementById("baseMetaTitle").textContent = state.lang === "zh" ? cur.titleZh : cur.titleEn;
  document.getElementById("baseMetaNote").textContent = state.lang === "zh" ? cur.noteZh : cur.noteEn;
}

function setupBaselineArrows() {
  document.getElementById("basePrevBtn").addEventListener("click", () => {
    state.baselineIndex = (state.baselineIndex - 1 + BASELINE_COMPARISONS.length) % BASELINE_COMPARISONS.length;
    renderBaselines();
  });
  document.getElementById("baseNextBtn").addEventListener("click", () => {
    state.baselineIndex = (state.baselineIndex + 1) % BASELINE_COMPARISONS.length;
    renderBaselines();
  });
}

/* ==========================================================================
   Speed, Quick Start, Copy, Lightbox & Scroll
   ========================================================================== */

function setupSpeedButtons() {
  ["t2vVideo", "baseVideo"].forEach((id) => {
    const v = document.getElementById(id);
    if (v) v.addEventListener("click", () => (v.paused ? v.play().catch(() => {}) : v.pause()));
  });

  document.querySelectorAll(".spd-btn[data-speed-target]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.dataset.speedTarget;
      const rate = Number(btn.dataset.rate) || 1;
      const vid = document.getElementById(targetId);

      if (targetId === "stageVideo") {
        state.stageRate = rate;
        document.querySelectorAll("#galleryStack video").forEach((v) => { v.playbackRate = rate; });
      }
      if (targetId === "t2vVideo") state.t2vRate = rate;
      if (targetId === "baseVideo") state.baselineRate = rate;
      if (vid) vid.playbackRate = rate;

      document.querySelectorAll(`.spd-btn[data-speed-target="${targetId}"]`).forEach((b) => {
        b.classList.toggle("active", Number(b.dataset.rate) === rate);
      });
    });
  });
}

function setupStageProgress() {
  const pairs = [
    ["stageVideo", "stageProgressFill"],
    ["t2vVideo", "t2vProgressFill"],
    ["baseVideo", "baseProgressFill"]
  ];
  pairs.forEach(([vidId, fillId]) => {
    const v = document.getElementById(vidId);
    const fill = document.getElementById(fillId);
    if (!v || !fill) return;
    const update = () => {
      const dur = v.duration || 0;
      const pct = dur > 0 ? Math.min(100, Math.max(0, (v.currentTime / dur) * 100)) : 0;
      fill.style.width = `${pct}%`;
    };
    v.addEventListener("timeupdate", update);
    v.addEventListener("loadedmetadata", update);
    v.addEventListener("emptied", () => { fill.style.width = "0%"; });
  });
}

function setupParadigmJumps() {
  document.querySelectorAll("[data-jump-gallery]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const group = btn.dataset.jumpGallery;
      if (!OUR_RESULTS[group]) return;
      state.galleryGroup = group;
      state.galleryIndex = 0;
      state.galleryView = "theater";
      state.stagePausedByUser = false;
      renderGalleryTabs();
      renderGalleryContent();
      const galleryEl = document.getElementById("gallery");
      if (galleryEl) galleryEl.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });
}

function setupLightbox() {
  const modal = document.getElementById("lightbox");
  const img = document.getElementById("lightboxImg");
  const cap = document.getElementById("lightboxCap");
  const closeBtn = document.getElementById("lightboxClose");

  const viewport = modal.querySelector(".lightbox-body");
  const scales = modal.querySelectorAll("[data-scale]");

  function setScale(scale, x = .5, y = .5) {
    scales.forEach(btn => {
      const active = Number(btn.dataset.scale) === scale;
      btn.setAttribute("aria-pressed", String(active));
      btn.classList.toggle("active", active);
    });
    img.style.width = (100 * scale) + "%";
    img.classList.toggle("magnified", scale > 1);
    // Keep the selected detail centered inside the scrollable figure.
    viewport.scrollLeft = img.clientWidth * x - viewport.clientWidth / 2;
    viewport.scrollTop = img.clientHeight * y - viewport.clientHeight / 2;
  }

  scales.forEach(btn => btn.addEventListener("click", () => {
    const x = (viewport.scrollLeft + viewport.clientWidth / 2) / img.clientWidth;
    const y = (viewport.scrollTop + viewport.clientHeight / 2) / img.clientHeight;
    setScale(Number(btn.dataset.scale), x, y);
  }));
  img.addEventListener("click", e => {
    const scale = img.classList.contains("magnified") ? 1 : 2;
    setScale(scale, e.offsetX / img.clientWidth, e.offsetY / img.clientHeight);
  });

  document.querySelectorAll("[data-zoom-src]").forEach(trigger => {
    trigger.addEventListener("click", () => {
      img.src = trigger.dataset.zoomSrc;
      img.alt = trigger.querySelector("img").alt;
      if (trigger.dataset.zoomCapKey) cap.innerHTML = t(trigger.dataset.zoomCapKey);
      else cap.textContent = img.alt;
      closeBtn.setAttribute("aria-label", state.lang === "zh" ? "关闭" : "Close");
      document.body.classList.add("modal-open");
      modal.showModal();
      setScale(1);
      closeBtn.focus();
    });
  });
  closeBtn.addEventListener("click", () => modal.close());
  modal.addEventListener("click", e => { if (e.target === modal) modal.close(); });
  modal.addEventListener("close", () => {
    document.body.classList.remove("modal-open");
    img.removeAttribute("src");
  });
}

function setupScrollEffects() {
  const navbar = document.getElementById("navbar");
  const progressBar = document.getElementById("navProgressBar");
  const navLinks = Array.from(document.querySelectorAll(".nav-links a[data-nav]"));

  const onScroll = () => {
    const y = window.scrollY;
    navbar.classList.toggle("scrolled", y > 24);
    if (progressBar) {
      const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      progressBar.style.width = `${Math.min(100, Math.max(0, (y / maxScroll) * 100))}%`;
    }
    if (y < 240) {
      navLinks.forEach((a) => a.classList.remove("active"));
    }
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  const sections = navLinks.map((a) => document.getElementById(a.dataset.nav)).filter(Boolean);
  if ("IntersectionObserver" in window && sections.length) {
    const spy = new IntersectionObserver(
      (entries) => {
        if (window.scrollY < 240) return;
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            navLinks.forEach((a) => a.classList.toggle("active", a.dataset.nav === entry.target.id));
          }
        });
      },
      { rootMargin: "-22% 0px -65% 0px", threshold: 0 }
    );
    sections.forEach((s) => spy.observe(s));
  }

  const glossary = document.querySelector(".glossary-pop");
  if (glossary) {
    const menu = glossary.querySelector(".glossary-menu");
    const alignGlossary = () => {
      if (!glossary.open || !menu) return;
      menu.style.left = "";
      menu.style.right = "";
      menu.style.transform = "";
      const rect = menu.getBoundingClientRect();
      const pad = 14;
      if (rect.left < pad) {
        menu.style.left = "0";
        menu.style.right = "auto";
        const r2 = menu.getBoundingClientRect();
        if (r2.right > window.innerWidth - pad) {
          menu.style.transform = `translateX(${Math.round(window.innerWidth - pad - r2.right)}px)`;
        }
      } else if (rect.right > window.innerWidth - pad) {
        menu.style.right = "0";
        menu.style.left = "auto";
        const r2 = menu.getBoundingClientRect();
        if (r2.left < pad) {
          menu.style.transform = `translateX(${Math.round(pad - r2.left)}px)`;
        }
      }
    };
    glossary.addEventListener("toggle", alignGlossary);
    window.addEventListener("resize", alignGlossary, { passive: true });
    document.addEventListener("click", (e) => {
      if (glossary.open && !glossary.contains(e.target)) glossary.open = false;
    });
  }
}

/* ==========================================================================
   Bootstrap
   ========================================================================== */

async function showGitHubStars() {
  const badge = document.getElementById("repo-stars");
  try {
    const response = await fetch("https://api.github.com/repos/Orange-3DV-Team/MoBack");
    if (!response.ok) return;
    const { stargazers_count: count } = await response.json();
    if (!Number.isInteger(count)) return;
    badge.textContent = "☆ " + count.toLocaleString();
    badge.hidden = false;
  } catch {
    // The repository link works even when the public API is unreachable.
  }
}

document.addEventListener("DOMContentLoaded", () => {
  showGitHubStars();
  const savedLang = new URLSearchParams(location.search).get("lang") || safeGet("moback_lang");
  if (savedLang === "zh" || savedLang === "en") state.lang = savedLang;

  document.getElementById("langToggle").addEventListener("click", () => {
    state.lang = state.lang === "en" ? "zh" : "en";
    safeSet("moback_lang", state.lang);
    applyLanguage();
  });

  const menu = document.getElementById("menuToggle");
  function setMenu(open) {
    menu.setAttribute("aria-expanded", String(open));
    document.getElementById("links").classList.toggle("open", open);
  }
  menu.onclick = () => setMenu(menu.getAttribute("aria-expanded") !== "true");
  document.getElementById("links").onclick = () => setMenu(false);
  document.addEventListener("keydown", e => { if (e.key === "Escape") setMenu(false); });
  setupHeroCinema();
  setupGalleryControls();
  setupBaselineArrows();
  setupSpeedButtons();
  setupStageProgress();
  setupParadigmJumps();
  setupScreening();
  setupCopyButtons();
  setupLightbox();
  setupScrollEffects();
  initVideoObserver();
  applyLanguage();
});
