# -*- coding: utf-8 -*-
"""生成 IkunOdyssey 项目面试模拟文档 (docx)
用法: python gen_interview_docx.py [输出路径，可选]
"""
import sys
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

DOC_PATH = r"c:\Users\Yan\Desktop\unity\Demo\IkunOdyssey_面试模拟.docx"
if len(sys.argv) > 1:
    DOC_PATH = sys.argv[1]

doc = Document()

# ---------- 全局样式 ----------
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

ZH = "微软雅黑"
DARK = RGBColor(0x1F, 0x1F, 0x1F)
BLUE = RGBColor(0x2E, 0x5F, 0x8A)
GRAY = RGBColor(0x59, 0x59, 0x59)


def set_run(run, size=10.5, bold=False, color=DARK, name=ZH, italic=False):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def h1(text):
    p = doc.add_heading(level=1)
    r = p.add_run(text)
    set_run(r, 18, True, BLUE)
    return p


def h2(text):
    p = doc.add_heading(level=2)
    r = p.add_run(text)
    set_run(r, 14, True, BLUE)
    return p


def h3(text, color=BLUE):
    p = doc.add_heading(level=3)
    r = p.add_run(text)
    set_run(r, 12, True, color)
    return p


def para(text, size=10.5, bold=False, color=DARK, indent=0.0):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.left_indent = Cm(indent)
    r = p.add_run(text)
    set_run(r, size, bold, color)
    return p


def q(text):
    """面试官提问（加粗深色）"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    r = p.add_run("【面试官】" + text)
    set_run(r, 11, True, RGBColor(0x8A, 0x2E, 0x2E))
    return p


def a(text):
    """候选人回答（缩进灰色）"""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.6)
    r = p.add_run("【回答】" + text)
    set_run(r, 10.5, False, GRAY)
    return p


def note(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.6)
    r = p.add_run(text)
    set_run(r, 9.5, False, GRAY, italic=True)
    return p


# =====================================================================
# 封面标题
# =====================================================================
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("IkunOdyssey 游戏开发岗位模拟面试文档")
set_run(r, 22, True, BLUE)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("—— 米哈游 / 网易风格 · 项目深挖 + 完整追问链 + 基础热身题")
set_run(r, 12, False, GRAY)

doc.add_paragraph()

# =====================================================================
# 第一部分 项目总体介绍
# =====================================================================
h1("第一部分  项目总体介绍")

h2("1.1 基本信息")
for line in [
    "· 产品名：IkunOdyssey（解决方案名 OdysseyDemo），Unity 3D 平台跳跃游戏",
    "· 引擎版本：Unity 2023.2.20f1c1，渲染管线：URP 16.0.6",
    "· 技术栈：新输入系统（Input System 1.7.0）、Cinemachine、AI Navigation、Unity Splines",
    "· 代码规模：C# 脚本 2000+ 文件，核心框架位于 PLAYER TWO/Platformer Project",
]:
    para(line)

h2("1.2 目录结构与模块职责")
for line in [
    "· PLAYER TWO/Platformer Project —— 核心游戏框架：Player（玩家）、Enemy（敌人状态机）、Entity（通用实体）、Level（关卡系统）、Game（游戏管理/存档）、Misc（收集物/移动平台/传送门等机制）",
    "· Examples/Scenes —— 游戏流程场景：TitleScreen（标题）→ FileSelect（存档选择）→ LevelSelect（关卡选择）→ TestLevelScene（主测试关卡）",
    "· GameMain/Entity/Enemies/ji —— 自定义敌人模型（鸡 + 篮球，与游戏名 IkunOdyssey 呼应）",
    "· Resources/佩佩手办最终版 —— 佩佩手办模型；ithappy/Sweet_Land —— 甜品主题角色资源包",
]:
    para(line)

h2("1.3 项目亮点（面试自我介绍可用）")
for line in [
    "1. 完整的游戏闭环：标题 → 选档 → 选关 → 游玩 → 存档/计分/重生，存档为多槽位 JSON 方案；",
    "2. 泛型状态机架构：20 个玩家状态、配置化创建（Inspector 类名 + 反射）、事件驱动解耦表现层；",
    "3. 平台跳跃手感体系：土狼跳、跳跃缓冲、可变跳跃高度、重力分段、空中高加速度、十字死区；",
    "4. 数据驱动调参：手感参数全部集中为 ScriptableObject（PlayerStats），策划可直接在编辑器调参；",
    "5. 自研运动学控制：CharacterController + SphereCast 自研地面检测（落地判定含坡度校验）。",
]:
    para(line)

# =====================================================================
# 第二部分 玩家系统深度分析
# =====================================================================
doc.add_page_break()
h1("第二部分  玩家系统深度分析（Player.cs）")

h2("2.1 状态机设计")

h3("2.1.1 架构层次（四层泛型框架）")
for line in [
    "EntityState<T>（抽象状态基类：Enter / Exit / Step / OnContact 四个生命周期）",
    "   └── PlayerState（= EntityState<Player>，玩家状态基类）",
    "EntityStateManager<T>（状态容器：List + Dictionary<Type>，统一管理切换与事件）",
    "   └── PlayerStateManager（Inspector 中配置状态类名字符串数组）",
    "Player（= Entity<T>，持有 states / inputs / stats / health 等核心引用）",
]:
    para(line, indent=0.5)

h3("2.1.2 关键设计决策")
for line in [
    "· 状态是纯 C# 类而非 MonoBehaviour：由 EntityState.CreateListFromStringArray 通过反射（Activator.CreateInstance）按类名批量创建，避免组件开销，启动时执行一次代价可忽略；",
    "· 三种切换 API：Change<TState>() 泛型切换、Change(int) 索引切换、Change(EntityState<T>) 实例切换；",
    "· 切换时序：旧状态 Exit → 触发 onExit → 新状态 Enter → 触发 onEnter / onChange 事件；",
    "· 驱动方式：Entity.Update() → HandleStates() → states.Step() → current.Step(entity)，状态内部自行判断条件并发起切换（集中式状态机）；",
    "· 状态索引：states.index 即状态在 Inspector 配置数组中的位置，动画系统依赖该索引驱动 Animator。",
]:
    para(line)

h3("2.1.3 状态清单与切换条件")
states_data = [
    ("地面基础态", [
        ("IdlePlayerState", "默认初始态 / 落地（Fall→Idle）", "有输入或速度>0→Walk；按下蹲→Crouch"),
        ("WalkPlayerState", "有移动输入或有水平速度", "反向输入（dot < -0.8）→Brake；无输入且速度归零→Idle"),
        ("BrakePlayerState", "反方向输入（急停转向）", "减速结束回 Walk"),
        ("Crouch / Crawling", "按住下蹲键", "松开回 Idle/Walk"),
    ]),
    ("空中态（Fall 为空中枢纽）", [
        ("FallPlayerState", "离地（!isGrounded）或任何跳跃", "落地→Idle；可派生冲刺/俯冲/踩踏/滑翔/挂边"),
        ("DashPlayerState", "按冲刺键：地面冷却 0.5s 或空中次数<1", "0.3s 后：地面→Walk，空中→Fall"),
        ("AirDivePlayerState", "空中按下俯冲键（不持物）", "落地减速至 0 → 反弹跳 → Fall"),
        ("StompPlayerState", "空中按下踩踏键", "落地硬直 0.5s 后回 Idle"),
        ("GlidingPlayerState", "空中按住滑翔键（下落中）", "落地→Idle / 松键→Fall"),
        ("WallDragPlayerState", "下落中撞墙（重力降至 12）", "蹬墙跳（高 15 / 距 8）"),
        ("PoleClimbingPlayerState", "碰到带 Pole 组件的杆", "杆上跳（高 15 / 距 8）"),
        ("LedgeHanging / LedgeClimbing", "下落中射线检测到边缘", "攀爬 1s 后上岸"),
    ]),
    ("动作 / 其他态", [
        ("SpinPlayerState / BackflipPlayerState", "旋转攻击 / 后空翻", "0.5s / 动作结束"),
        ("SwimPlayerState", "进入水体触发器", "离开水域"),
        ("RailGrindPlayerState", "Spline 轨道检测命中", "离开轨道"),
        ("HurtPlayerState / DiePlayerState", "受击 / 死亡", "恢复 / 重生"),
    ]),
]
for group, rows in states_data:
    h3("▍" + group)
    for name, enter, leave in rows:
        para("· %s —— 进入：%s；离开：%s" % (name, enter, leave))

h3("2.1.4 跳跃系统（手感核心）")
for line in [
    "Player.Jump() 集成现代平台跳跃三大宽容机制：",
    "1. 多段跳：jumpCounter 在 [1, multiJumps) 区间内可再跳（默认 multiJumps=1，即二段跳）；",
    "2. 土狼跳：离地 0.15s 内仍可起跳（Time.time < lastGroundTime + coyoteJumpThreshold）；",
    "3. 可变跳跃高度：松开跳跃键时若上升速度超过 minJumpHeight，立即截断为 minJumpHeight（轻按跳得低）。",
    "· jumpCounter 在 Awake 中监听 OnGroundEnter 事件自动重置（落地即重置空中技能次数）；",
    "· 跳跃缓冲：PlayerInputManager 记录按下时刻，GetJumpDown 在 0.15s 窗口内触发并消费一次；",
    "· 跳跃后直接切换 FallPlayerState（跳起 = 必然下落，无需独立跳跃状态）。",
]:
    para(line)

h2("2.2 移动逻辑与手感参数")
h3("2.2.1 核心加速算法（Entity.Accelerate）")
for line in [
    "将水平速度分解为“沿移动方向分量 + 垂直方向分量”：",
    "· 沿向分量：以 acceleration 逼近 topSpeed（Clamp 到 ±topSpeed），控制加速快慢；",
    "· 转向分量：以 turningDrag 用 Vector3.MoveTowards 衰减归零，控制转向“重量感”；",
    "· 两者相加即为新速度 —— 加速与转向是同一连续过程，参数直觉、帧率无关（全部乘 Time.deltaTime）。",
]:
    para(line)

h3("2.2.2 手感参数总表（PlayerStats ScriptableObject）")
param_rows = [
    ("地面移动", "acceleration / topSpeed / turningDrag", "13 / 6 / 28", "起步快、转向利落"),
    ("奔跑（Shift）", "runningAcceleration / TopSpeed / TurningDrag", "16 / 7.5 / 14", "高速时转向更“重”"),
    ("空中", "airAcceleration", "32", "空中操控远超地面，滞空修正强"),
    ("减速", "friction / deceleration / slopeFriction", "28 / 28 / 18", "坡上更滑"),
    ("重力", "gravity（上升）/ fallGravity（下落）", "38 / 65", "下落更重，坠落感"),
    ("极限下落", "gravityTopSpeed", "50", "防止无限加速"),
    ("跳跃", "maxJumpHeight / minJumpHeight", "17 / 10", "按住满跳、轻按小跳"),
    ("宽容机制", "coyoteJumpThreshold / 跳跃缓冲", "0.15s / 0.15s", "土狼跳 + 输入缓冲"),
    ("多段跳", "multiJumps", "1", "额外一段，共二段跳"),
    ("转向", "rotationSpeed", "970°/s", "朝向平滑跟随"),
    ("贴地", "snapForce", "15", "防离地浮空"),
    ("冲刺", "dashForce / duration / 冷却", "25 / 0.3s / 0.5s", "空中 1 次，结束后钳回 topSpeed"),
]
for group, params, val, effect in param_rows:
    para("· %s：%s = %s —— %s" % (group, params, val, effect))

h3("2.2.3 地形交互细节")
for line in [
    "· 地面检测：SphereCast 向下 + EvaluateLanding 双重校验（命中点低于脚部 且 法线与竖直方向夹角 < slopeLimit）；",
    "· 移动平台：检测到 Platform 标签时成为平台子物体（transform.parent），离开时解绑；",
    "· 贴地吸附：SnapToGround 恒定向下的力 15，防止悬空抖动；",
    "· 帧循环：状态机（逻辑）→ controller.Move（移动）→ Spline 检测 → 地面检测 → 接触转发，均在 Entity.Update 中按序执行。",
]:
    para(line)

h2("2.3 输入系统映射（Input System）")
for line in [
    "输入资产 Player Input Actions（单一 Gameplay map），PlayerInputManager 缓存 15 个动作：",
    "· Movement：WASD / 左摇杆 → GetMovementCameraDirection()（绕相机 Y 轴旋转，按 W 永远朝屏幕前方）；",
    "· Jump：Space / 手柄A → GetJumpDown()（0.15s 缓冲）/ GetJumpUp()；",
    "· Run：LeftShift / X → GetRun() 按住；Dash：F / LB；Spin：鼠标左键 / RT；Stomp：E / B；",
    "· AirDive：Q / LT；Crouch：Q / LT（按住）；Glide：鼠标右键 / RB；PickAndDrop：G / Y；Pause：Esc / Start；",
    "· 十字死区：GetAxisWithCrossDeadZone 用十字形死区（保留对角输入精度）替代默认圆形死区，并重新映射 0-1；",
    "· 注意：Q（Crouch/AirDive/GrindBrake）与鼠标右键（Dive/Glide/ReleaseLedge）存在按键复用，依赖状态机保证同时只响应一个。",
]:
    para(line)

h2("2.4 动画 / 音效联动")
for line in [
    "动画（PlayerAnimator）—— 参数驱动 + 事件触发双通道：",
    "· LateUpdate 同步参数：State / Last State（状态索引）、Lateral/Vertical Speed、动画倍速（横向速度/topSpeed，最小 0.5）、Jump Counter、Is Grounded、Is Holding；",
    "· 监听 states.events.onChange → SetTrigger(\"On State Changed\") 驱动过渡；",
    "· ForcedTransition 跳表：从特定状态退出时强制 animator.Play() 指定动画，解决过渡延迟导致的动作突兀。",
    "音效（PlayerAudio）—— 纯事件驱动：",
    "· 监听 playerEvents：OnJump→随机跳跃声、OnHurt→随机受伤声、OnSpin/OnAirDive→attack+专属声叠加、OnDashStarted→冲刺声、OnPickUp→lift+pickUp 叠加；",
    "· 滑轨循环音效使用独立 grindAudio 音源，OnRailsEnter/Exit 控制启停；与 LevelPauser 联动暂停/恢复。",
    "联动闭环：输入 → 状态机 Step/动作方法 → 状态切换事件 → 动画；动作事件 → 音效 + 重置技能次数（事件解耦）。",
]:
    para(line)

# =====================================================================
# 第三部分 模拟面试问答
# =====================================================================
doc.add_page_break()
h1("第三部分  模拟面试问答（米哈游 / 网易风格）")

h2("3.1 项目深挖（米哈游风格）")

q("介绍一下你这个平台跳跃项目的整体架构，重点说玩家状态机。")
a("整个框架是“实体-状态机-数据驱动”三层结构。底层是泛型框架 EntityState<T>（Enter/Exit/Step/OnContact 四个生命周期）和 EntityStateManager<T>（状态列表+字典统一管理切换）。玩家状态共 20 个：地面态（Idle/Walk/Brake/Crouch/Crawling）、空中态（Fall/Dash/AirDive/Stomp/Glide）、交互态（WallDrag/PoleClimbing/LedgeHanging/RailGrind/Swim）与动作态（Spin/Backflip/Hurt/Die）。关键设计：状态是纯 C# 类而非 MonoBehaviour，通过 PlayerStateManager 在 Inspector 配一串类名，运行时用 Activator.CreateInstance 反射批量创建；切换是集中式的——每个状态的 OnStep 主动判断条件并调用 states.Change<T>()，切出触发旧状态 Exit、切入触发新状态 Enter，同时发出 onEnter/onExit/onChange 事件。所有手感参数集中在 PlayerStats 这个 ScriptableObject 中，策划可直接在编辑器调参。")
q("追问：状态为什么不用 MonoBehaviour，用反射创建？")
a("状态无自己的组件需求，纯 C# 类避免了 20 个组件挂载的开销与 Inspector 混乱；反射只在启动时执行一次，代价可忽略。缺点是状态不能享受 Unity 生命周期，所以统一由管理器每帧 Step() 驱动。")
q("追问：切换状态时如果 Enter 里又调 Change，会怎样？")
a("Change 是同步执行的，没有切换队列。若 A 的 Enter 里切 B，会立刻打断 A 的 Enter 进入 B；深度嵌套会爆栈。实际代码中无此写法，但严谨做法是加“待切换状态缓存，下一帧生效”，这是可改进点。")

q("谈谈你的移动手感调优，具体说说加速和转向是怎么做的。")
a("核心是 Entity.Accelerate 的速度分解算法：把水平速度分解为“沿输入方向分量”与“垂直方向转向分量”。沿向分量以加速度逼近最高速度（Clamp 到 ±topSpeed），转向分量以 turningDrag 用 MoveTowards 衰减到零，两者相加。好处是加速与转向是同一连续过程，转向阻尼越大角色越“重”，调参直觉。参数上：地面加速度 13、奔跑 16、空中 32——空中加速度特意高于地面，让玩家滞空时仍能精细修正落点；重力分段：上升 38、下落 65，下落更重产生坠落感；再加上土狼跳 0.15s、跳跃缓冲 0.15s、可变跳跃高度（松键截断到 minJumpHeight 10），三者构成“舒服的跳跃”。")
q("追问：什么是土狼跳和跳跃缓冲？没有它们会怎样？")
a("土狼跳：离开地面后 0.15s 内仍允许起跳（用 lastGroundTime 记录离地时刻）。跳跃缓冲：按下跳跃后 0.15s 内落到地面仍会触发跳跃（PlayerInputManager 记录按下时间戳）。没有它们，玩家在平台边缘起跳会经常“明明按了跳却不跳”，产生强烈挫败感——这两个是平台跳跃游戏的用户宽容机制。")

h2("3.2 物理与碰撞（混合风格）")

q("你用的是 CharacterController 而不是 Rigidbody，为什么？CharacterController 没有 isGrounded，你怎么做的？")
a("平台跳跃要求对速度有完全精确的控制（瞬时起跳、精确截断、固定跳跃高度），Rigidbody 受物理引擎步长与力的叠加影响，手感发飘且难以复现；CharacterController 是纯运动学驱动，controller.Move(velocity * dt) 完全由我控制，手感确定性强。地面检测是自研的：每帧 HandleGround 用 SphereCast 向下检测（半径取角色半径，距离为半高+偏移），命中后还要过 EvaluateLanding 两道校验——命中点在脚下（IsPointUnderStep）且法线与竖直方向夹角小于 slopeLimit，才判定落地并触发 OnGroundEnter；未命中则 ExitGround 并记录 lastGroundTime。另外站上移动平台时把角色设为平台子物体，平台移动角色自然跟随。")
q("追问：为什么落地判定要加 slopeLimit 角度校验？")
a("防止角色“吸”在过陡的坡壁上。SphereCast 扫到侧面墙体也会命中，若只看命中点位置，角色会被误判落地导致重力消失，出现挂墙不掉的 bug。加上角度校验后只有坡度可走的地面才算落地。")

q("角色在空中时，接触墙面、杆子、边缘分别怎么处理？")
a("依赖 OverlapCapsuleNonAlloc 每帧扫描周围碰撞体，命中后转发给当前状态的 OnContact。Fall 状态里按序尝试：WallDrag——下落中前方 CapsuleCast 命中墙面且速度向下，进入墙滑状态（重力降到 12），可蹬墙跳（水平 8、垂直 15）；GrabPole——碰到带 Pole 组件的杆进入爬杆，可上下移动与杆上跳；LedgeGrab——下落且前方/上方无阻挡、下方射线命中边缘（排除球体与胶囊体避免误抓），进入挂边状态，可横向移动后攀爬。优先级上墙滑 > 抓杆 > 挂边，保证擦墙时优先吸墙而非直接掉落。受伤、冲刺等状态复用同一套接触转发。")

h2("3.3 输入系统（米哈游风格）")

q("你的输入用了 Input System，为什么移动方向要基于相机？死区怎么处理？")
a("3D 平台跳跃的移动必须“以相机朝向为基准”：GetMovementCameraDirection 把摇杆/WASD 输入绕相机 Y 轴旋转映射到世界空间，按 W 永远朝屏幕前方走，玩家不会因视角旋转迷失方向。死区上使用十字形死区替代 Input System 默认圆形死区：圆形死区会吃掉对角线输入的一圈幅度，导致斜向移动输入量不满；十字死区对 x/y 轴分别判断（RemapToDeadzone 将超过死区的值重新映射回 0-1），斜向输入更精确，对需要精确方向控制的平台跳跃更重要。")
q("追问：跳跃为什么不用 WasPressedThisFrame 直接判断？")
a("直接判断会丢失“起跳前最后一瞬间按下”的输入。我用时间戳缓存：按下时记录 m_lastJumpTime，GetJumpDown 在 0.15s 缓冲窗口内返回 true 且只消费一次，这就是跳跃缓冲的实现，配合土狼跳保证手感。")

h2("3.4 动画与事件联动（网易风格）")

q("玩家动画怎么和状态机同步？为什么会有 ForcedTransition？")
a("双通道：参数驱动 + 事件触发。PlayerAnimator 在 LateUpdate 同步 9 个参数：State/Last State（状态索引 int）、Lateral/Vertical Speed、动画倍速（横向速度/topSpeed，最小 0.5 保证走路动画不僵硬）、Jump Counter、Is Grounded、Is Holding，动画师用这些参数搭 Blend Tree 与过渡。状态切换时监听 onChange 事件 SetTrigger(\"On State Changed\")。ForcedTransition 解决 Animator 过渡来不及的问题：某些动作（后空翻、挂边攀爬）过渡有延迟，角色会先播一帧走路再播动作，很突兀，因此配置了“从某状态退出时强制 animator.Play() 指定动画”的跳表，本质是逻辑状态机与表现状态机的同步问题用强制跳转兜底。")
q("追问：为什么不直接用 Animator 状态机管逻辑？")
a("Animator 状态机可视化、有过渡插值，但逻辑控制分散在动画资产中，难以实现多段跳、土狼跳这类需要精确时序与参数耦合的判断，调手感要频繁切换窗口。逻辑用代码状态机（精确可控）、表现用 Animator（负责过渡插值），各司其职，是行业主流做法。")

q("项目里大量用 UnityEvent 做解耦，你知道它的坑吗？")
a("第一，UnityEvent 有装箱与反射调用的 GC 开销，若每帧热点密集会产生分配压力；我的事件都是“动作发生才 Invoke”（跳跃、受伤、拾取），频率低所以没问题。第二，UnityEvent 序列化后是持久引用，Inspector 挂的事件会 hold 住 GameObject，对象池复用或销毁时要清理，否则序列化泄漏。第三，事件订阅要成对注册/反注册；PlayerAudio 在 Start 订阅但未在 OnDestroy 反订阅，这是隐患，单例对象影响较小，普通对象会泄漏。高性能版本可换 C# event + 集中式消息总线（Dictionary<Type, Delegate>）避免反射。")

h2("3.5 存档与数据（网易风格）")

q("讲讲你的存档系统，为什么用 JsonUtility？多存档槽怎么管理？")
a("存档链是 TitleScreen → FileSelect（选槽位）→ LevelSelect（选关卡）→ 关卡。数据模型 GameData：重试次数、关卡数组（锁定状态/金币/星星）、创建与更新时间（UTC）。GameSaver 负责序列化写盘，GameLoader 负责加载与失败兜底，按槽位索引区分存档文件。选 JsonUtility 是因为零依赖、与 Unity 序列化规则一致（支持 [Serializable] 类与字段）。局限也明显：不支持字典、多态与属性；若存档要扩展复杂结构，会迁移 Newtonsoft.Json 或 MessagePack（性能更好）。")
q("追问：存档损坏怎么办？")
a("当前是简单处理：JSON 反序列化失败捕获后走“新建存档”兜底。改进方案是双写+校验（写临时文件→校验→原子替换，或加 CRC/版本号字段，加载时先验版本），这是上线项目必须做的。")

h2("3.6 性能与设计模式（米哈游风格）")

q("你的 Entity 每帧调 SphereCast、CapsuleCast、OverlapCapsuleNonAlloc，性能上怎么看？")
a("已有几个设计上的注意点：OverlapCapsuleNonAlloc 用预分配缓冲区（m_contactBuffer）避免 GC；射线/球体检测是固定频率的轻量 API；状态用字典按类型查找；Animator 参数全部 StringToHash 缓存避免字符串开销。可优化点：角色每帧物理查询 4 次（地面、轨道、接触、动作），可合并为一次 Overlap 复用结果；物理查询在主线程执行，必要时可隔帧降频。对单角色平台跳跃，当前量级完全没问题。")
q("追问：项目里性能瓶颈最可能在哪？")
a("场景是 4.6MB 的 TestLevelScene，最大风险是美术资源（网格、材质、特效）的 DrawCall 与内存占用，而非逻辑。会先用 Profiler 看 DrawCall/SetPass、贴图内存与 GC Alloc，必要时合批、减面、做图集。逻辑层最该优化的是 Singleton.instance——它用 FindObjectOfType 惰性查找，每帧频繁调用有性能开销，应在 Awake 缓存。")

q("项目中用到的设计模式，挑三个说说优缺点。")
a("1. 状态模式（玩家状态机）：把 20 种行为拆成独立类，新增动作只加类不改旧逻辑，符合开闭原则；代价是类膨胀、状态间隐式耦合。2. 观察者/事件模式（playerEvents/entityEvents）：逻辑层与表现层解耦，加新音效不改 Player 代码；代价是事件流不可见、UnityEvent 有 GC 开销。3. 单例模式（Game/GameLoader/Singleton 基类）：全局访问方便；缺点是隐藏依赖、不利于测试与协作，改进方向是依赖注入。补充：PlayerStats 是 ScriptableObject，本质是享元模式——一份数据资产被多个实体共享，内存友好且支持数据驱动调参。")

h2("3.7 开放题（大厂必考）")

q("如果让你重写这个项目的状态机，你会怎么设计？")
a("当前是“集中式状态机 + 状态内主动切换”，我会做四点升级：1. 状态切换加队列——Change 请求先入队、帧末统一执行，避免嵌套切换与同帧多次切换的时序问题；2. 显式转移表——状态允许的切换目标与条件集中声明，便于检查非法转移（如地面态不能直接进墙滑），类似 Animator Transition 配置化；3. 动画与逻辑状态彻底分离——逻辑状态机管行为，动画参数映射独立配置；4. 状态创建改为预置实例 + 对象池，去掉反射。另会补充状态机可视化调试工具（EditorWindow 实时显示当前状态与转移记录）。")

q("平台跳跃游戏的“手感”你觉得本质是什么？你项目里哪些参数在服务手感？")
a("手感的本质是输入到反馈的“响应性”与“宽容度”：玩家每个操作都要有及时、符合直觉的反馈，同时系统要容忍不精确操作。响应性：跳跃瞬时速度赋值（不是力累积）、空中加速度 32 高于地面 13、冲刺直接赋值 25 推力；宽容度：土狼跳 0.15s、跳跃缓冲 0.15s、可变跳跃高度、落地吸附 snapForce=15 防悬空；一致性：速度完全由代码控制（运动学驱动），全部乘 Time.deltaTime 保证帧率无关。一句话：手感调优就是调“加速度、速度上限、重力、缓冲时间”四个变量间的比例关系，其余都是组合变体。")

q("假设玩家反馈“跳跃太飘，下落很慢”，你会怎么排查和调整？")
a("按“参数定位 → 单变量调优 → 实测验证”流程：1. 定位参数：下落慢涉及 fallGravity（当前 65）与 gravityTopSpeed（50），先提 fallGravity 到 80-90 验证；“太飘”可能是 maxJumpHeight（17）过高或上升段 gravity（38）太小；2. 单变量调整：一次只改一个参数，配合 A/B 对比，避免参数互相掩盖；3. 工具化：参数都在 PlayerStats SO 中，配合 OnDrawGizmos 画出跳跃轨迹预测线，直观看到最高点/滞空时间变化；4. 数据化手感：记录起跳到落地的帧时间与位移，量化“飘”的程度，而非凭感觉调。")

h2("3.8 基础热身题（一面高频送分题）")
para("基础题讲究“快、准、稳”：先给结论，再补一句原理，最好顺带关联到自己的项目。以下每题附参考回答。", color=GRAY)

easy_qa = [
    ("C# 值类型和引用类型的区别？",
     "值类型（int、float、struct、enum）存栈上，赋值拷贝值；引用类型（class、string、数组）存堆上，赋值拷贝引用地址。相等判断：值类型比内容，引用类型默认比地址。项目里 PlayerStats 是 ScriptableObject（引用类型），多个实体共享同一份实例，体现享元思想。"),
    ("string 拼接为什么慢？怎么优化？",
     "string 是不可变类型，每次拼接都会创建新字符串对象，循环拼接会产生大量 GC 分配。优化用 StringBuilder（可变缓冲区）或 string.Format/插值，避免循环内直接 +。"),
    ("接口和抽象类怎么选？",
     "抽象类：可含共享字段与默认实现、单继承，适合“是什么”的层级关系（如 EntityBase → Entity<T>）；接口：多实现、只声明契约，适合“能做什么”的能力组合（如 IEntityContact 接触回调）。项目里实体基类用抽象类，实体间交互用接口。"),
    ("委托（delegate）和事件（event）的区别？",
     "事件是委托的封装：类外部只能 += / -= 订阅，不能直接 Invoke、不能整体赋值，防止外部随意触发；委托本身可以被任意调用。项目里用 UnityEvent（Unity 对事件的序列化封装）解耦逻辑层与表现层。"),
    ("Unity 生命周期顺序是什么？",
     "Awake（创建时，整个生命周期只执行一次）→ OnEnable（每次激活）→ Start（Awake 之后、第一帧 Update 之前）→ Update（每帧）→ LateUpdate（每帧，Update 之后）→ FixedUpdate（固定步长，物理）→ OnDisable → OnDestroy。项目里 Player 在 Awake 做初始化与事件订阅，Animator 参数在 LateUpdate 同步（等移动计算完再刷动画）。"),
    ("Update 和 FixedUpdate 的区别？",
     "Update 每帧调用一次，与帧率相关；FixedUpdate 按固定时间步长调用（默认 0.02s），与帧率无关，物理运算应放这里。项目移动逻辑目前在 Update 逐帧积分，若追求极致帧率无关可迁移到 FixedUpdate（代价是可能发生抖动，需配合插值）。"),
    ("协程（Coroutine）和线程（Thread）的区别？",
     "协程运行在主线程，通过 IEnumerator 的 yield 暂停/恢复，不能并行计算，但可以安全访问 Unity API；线程可并行计算，但不能直接操作 Unity 对象（引擎 API 非线程安全）。协程适合延时与分段逻辑（如延迟回收、等待动画完成）。"),
    ("Unity 的 GC 是什么？项目里怎么减少 GC？",
     "GC 自动回收堆上不再被引用的对象，触发时会暂停造成卡顿。减少手段：预分配复用（数组/List）、避免在 Update 里 new 对象与字符串拼接、用 NonAlloc 物理 API、用对象池。项目里 OverlapCapsuleNonAlloc + 预分配缓冲区 m_contactBuffer 就是为了省 GC。"),
    ("碰撞器（Collider）和触发器（Trigger）的区别？",
     "碰撞器有物理阻挡，触发 OnCollision* 回调；勾选 isTrigger 后失去阻挡只做检测，触发 OnTrigger* 回调。项目里水体用触发器（OnTriggerStay）检测进出，实体接触交互用 OverlapCapsuleNonAlloc 扫描。"),
    ("Time.deltaTime 是干什么的？为什么移动要乘它？",
     "deltaTime 是上一帧到本帧的耗时（秒）。速度乘上它后位移单位变成“米/秒”，无论帧率高低每秒移动距离一致，保证手感帧率无关。项目里所有加速、重力计算都乘了 Time.deltaTime。"),
    ("为什么尽量不用 FindObjectOfType？",
     "它会全场景遍历查找，性能差且引入隐式依赖，在 Update 里调用是性能杀手。正确做法：Awake 里 GetComponent 缓存引用，或直接在 Inspector 拖拽赋值。项目 Singleton 的惰性查找（FindObjectOfType）就是待改进点。"),
    ("对象池的原理和适用场景？",
     "预先创建一批实例，使用时取出、用完归还，避免频繁 Instantiate/Destroy 带来的 GC 分配与加载卡顿。适合子弹、敌人、特效这类高频生成销毁的对象；低频对象直接用 Instantiate 更简单。"),
]
for i, (question, answer) in enumerate(easy_qa, 1):
    q("Q%d：%s" % (i, question))
    a(answer)

# =====================================================================
# 第四部分 深度模拟追问链
# =====================================================================
doc.add_page_break()
h1("第四部分  深度模拟追问链：移动手感调优（米哈游风格完整链）")
para("本部分以“Q2 移动手感调优”为主干，模拟米哈游面试官从设计思路 → 底层原理 → 边界情况 → 帧率一致性 → 工程落地 → 主观题 的完整 8 轮追问链。", color=GRAY)

q("第 1 轮（开场）：谈谈你的移动手感调优，具体说说加速和转向是怎么做的。")
a("核心是 Entity.Accelerate 的速度分解算法：把水平速度分解为“沿输入方向分量”与“垂直方向转向分量”，沿向分量以加速度逼近 topSpeed（Clamp ±topSpeed），转向分量以 turningDrag 用 MoveTowards 衰减到零，两者相加得到新速度。地面加速度 13、奔跑 16、空中 32；重力分段上升 38 / 下落 65；土狼跳 0.15s、跳跃缓冲 0.15s、可变跳跃高度（17/10）。")

q("第 2 轮（原理深挖）：你的转向分量为什么用 MoveTowards 而不是 Lerp 插值？两者有什么区别？")
a("MoveTowards 是“以固定速率逼近”，每帧变化量 = turningDrag × dt，是线性衰减：行为可预测、参数直观（字面意思“每秒削减多少速度”），且乘 dt 后严格帧率无关。Lerp 是按比例逼近（每帧还剩 (1-t) 的比例），永不真正到达目标、呈指数衰减，实际速率与帧率强相关（同一 t 在 30fps 与 144fps 下实际衰减速度差异巨大），参数也难直观换算。手感参数体系里我优先选“线性、可预测、帧率无关”的表达方式。")
note("考察点：对 Unity 插值 API 语义的精确理解 + 帧率无关意识。可补充：Lerp 若用 Time.deltaTime 做 t 可以近似帧率无关，但物理直觉仍然不如 MoveTowards 直观。")

q("第 3 轮（反直觉追问）：空中加速度 32 比地面 13 高，不觉得反直觉吗？空中不是应该更难控制？")
a("这是平台跳跃的行业惯例而非直觉题。地面移动有摩擦力与贴地吸附帮忙“稳”，而空中玩家唯一能修正落点的就是水平加速度；若空中加速度低，跳跃抛物线完全由起跳瞬间决定，落点不可修正，容错极差。空中高加速度带来“跳跃轨迹可以实时微调”的手感。同时空中 topSpeed 仍然是 6 不放开——加速度只影响达到极速的快慢，不影响极限速度，因此不会破坏平衡。")
note("考察点：是否理解“加速度 vs 速度上限”两个维度的独立作用，以及手感调优背后的玩家体验逻辑。")

q("第 4 轮（细节验证）：松开方向键时角色如何停下？friction 和 deceleration 是什么关系？")
a("Walk 状态无输入时走 Friction() → Decelerate(friction)，以 28 的速率线性减速至零；反向输入时进入 Brake 状态急停转向。当前 friction 与 deceleration 数值相同（28），两个字段是框架保留的“摩擦”与“减速”语义区分，斜坡场景使用 slopeFriction=18——坡上摩擦更小，角色滑得更远，实现“下坡惯性”。另外转向分量不受 friction 影响，只受 turningDrag 影响，所以松开输入时角色按当前朝向直线减速，不产生“扭头急停”的违和感。")

q("第 5 轮（时序深挖）：你跳起来瞬间做了什么？为什么 Jump() 直接切到 Fall 而不是单独的 Jump 状态？")
a("Jump 内做四件事：jumpCounter++、verticalVelocity 直接赋 17（瞬时速度，非力累积）、切换 FallPlayerState、触发 OnJump 事件（音效/动画监听）。不需要独立 Jump 状态，因为跳跃是“瞬时事件 + 抛物线运动”：运动本身（重力、空中控制、落地检测）完全被 Fall 状态覆盖，独立状态只会复制 Fall 的逻辑。这是状态机设计的一个重要判断——状态粒度按“行为模式”切分，而不是按“动作名称”切分；同理 Spin、Dash 这类有独特运动规律的才需要独立状态。")
note("考察点：状态机设计哲学——状态是行为模式而非动作标签；避免重复代码。")

q("第 6 轮（帧率一致性）：你的手感在 30fps 和 144fps 下会完全一致吗？")
a("不敢说完全一致。所有速度变化都乘 Time.deltaTime，速度层面基本一致，但有两个隐患：第一，CharacterController.Move 的碰撞判定精度与帧率相关，高帧率每步位移更小、穿过窄缝的判定更宽松，表现为“高帧率更容易过某些极限操作”；第二，状态机跑在 Update（每帧）而物理默认 FixedUpdate（0.02s 固定步长），我的运动逻辑是逐帧积分，帧率越高积分步长越细，轨迹理论上会有细微差异。严格方案是运动逻辑统一走 FixedUpdate 或用累加器固定步长，但平台跳跃对这类微小差异不敏感，当前方案在可接受范围内。若追求极致，会做“固定步长模拟 + 插值渲染”。")

q("第 7 轮（物理公式验证）：为什么跳跃参数是“速度”17 而不是“米数”？17 这个数字怎么来的？")
a("maxJumpHeight=17 是初速度（m/s）而非高度米数，因为垂直运动是 v += g·dt 的积分，用初速度作为参数最直觉：按 h = v²/2g 反推，17²/(2×38) ≈ 3.8m 最高点，滞空时间约 2v/g ≈ 0.89s——这是平台跳跃的经典手感区间（3-4 米跳高、接近 1 秒滞空）。调参直接改 v 对应跳跃观感，比“输入米数再反算速度”更直接，也避免中间换算引入误差。")

q("第 8 轮（工程落地/策划协作）：如果策划说“跳跃要能跳 4 格方块”，你怎么落地？")
a("分三步：1. 换算——量方块高度（假设 1m），4 格即 4m，用 h=v²/2g 反推 v=√(2×38×4)≈17.4，微调即可；2. 规范化——建立“跳跃性能规范表”（跳高米数、跳远格数、滞空时间），把参数翻译成策划语言，避免双方各说各话；3. 可视化——在 PlayerStats 的 Custom Inspector 里绘制跳跃轨迹预测线（Gizmos），编辑器里拖动参数实时看到最高点与落点，策划自己也能验证“能不能跳 4 格”。最后通过实际关卡验证，因为平面公式没考虑落点平台高度差与空气加速度的修正。")

q("第 9 轮（收尾主观题）：整个手感体系里如果只能保留三个宽容机制，你选哪三个？")
a("土狼跳、跳跃缓冲、可变跳跃高度。理由：前两个解决“输入时机”的容错——跳早了（缓冲）与跳晚了（土狼跳），第三个解决“输入时长”的精细控制——轻点跳小跳、按住跳大跳。三者合起来覆盖了平台跳跃玩家 90% 的挫败场景：边缘起跳失误、连续按键丢失、高低差误判。空中加速度（32）是“修正能力”而非“宽容机制”，排第四；落地吸附是防抖动的“稳定性机制”，排第五。")
note("考察点：对游戏机制的价值排序与优先级判断能力，这是米哈游面试的常见收尾风格。")

# ---------- 总结 ----------
h2("面试官视角总结")
summary = [
    ("手感原理", "土狼跳/跳跃缓冲/可变跳高/重力分段/空中高加速度", "轨迹预测线等调试工具"),
    ("架构设计", "泛型状态机 + 事件解耦 + SO 数据驱动", "状态转移表、切换队列"),
    ("性能意识", "NonAlloc 缓冲、Hash 缓存、反射仅启动一次", "Singleton 的 FindObjectOfType 惰性查找"),
    ("工程化", "多存档槽、关卡解锁、失败兜底", "存档校验/原子写、事件反注册"),
    ("底层原理", "CC vs Rigidbody 取舍、自研地面检测", "物理查询合并优化"),
]
t = doc.add_table(rows=1, cols=3)
t.style = "Light Grid Accent 1"
hdr = t.rows[0].cells
for i, htxt in enumerate(["面试官关注维度", "你的项目亮点", "建议补强的点"]):
    hdr[i].paragraphs[0].add_run(htxt).bold = True
for row in summary:
    cells = t.add_row().cells
    for i, txt in enumerate(row):
        cells[i].text = txt

para("", size=6)
para("面试建议：主动把话题引向“手感参数表”与“状态机设计取舍”两块内容——这是本项目最有说服力的技术深度所在。", bold=True)

doc.save(DOC_PATH)
print("saved:", DOC_PATH)
