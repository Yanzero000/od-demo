# -*- coding: utf-8 -*-
"""生成 IkunOdyssey 项目【状态机 / 3C / 摄像机】专项模拟面试文档 (docx)
用法: python gen_interview_3c_docx.py [输出路径，可选]
内容来源: Demo 项目（PLAYER TWO/Platformer Project）实际代码
"""
import sys
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

DOC_PATH = r"c:\Users\Yan\Desktop\unity\Demo\IkunOdyssey_状态机3C摄像机面试模拟.docx"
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


def bullet(text, indent=0.6):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(indent)
    r = p.add_run(text)
    set_run(r, 10.5, False, DARK)
    return p


def q(text):
    """面试官提问（加粗深红）"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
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
# 封面
# =====================================================================
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("IkunOdyssey 专项模拟面试文档")
set_run(r, 22, True, BLUE)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("—— 状态机架构 · 3C 体系 · 摄像机 · 各状态实现与事件判断（含参考答案）")
set_run(r, 12, False, GRAY)

sub2 = doc.add_paragraph()
sub2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub2.add_run("内容基于 Demo 项目（PLAYER TWO/Platformer Project）实际源码，共 34 道模拟面试题")
set_run(r, 10, False, GRAY)

doc.add_paragraph()

# =====================================================================
# 第一部分 核心知识梳理
# =====================================================================
h1("第一部分  核心知识梳理（面试前必看）")

# ---------------- 1.1 状态机架构 ----------------
h2("1.1 状态机架构：四层泛型设计")

h3("① 分层结构")
bullet("EntityState<T>（泛型抽象状态基类）→ PlayerState（玩家状态中间层）→ EntityStateManager<T>（泛型状态管理器）→ PlayerStateManager（玩家状态机，挂载在 Player 上）")
bullet("T 约束为 T : Entity<T>（CRTP 模式），保证状态能拿到具体实体类型的强类型引用。")
bullet("状态是纯 C# 类（非 MonoBehaviour），由管理器统一创建、驱动，避免 20 个状态各自挂组件。")

h3("② 状态生命周期（EntityState<T>）")
bullet("Enter(entity)：重置 timeSinceEntered = 0 → 触发 onEnter 事件 → 调用子类 OnEnter。")
bullet("Exit(entity)：触发 onExit 事件 → 调用子类 OnExit。")
bullet("Step(entity)：调用子类 OnStep → timeSinceEntered += Time.deltaTime（状态内计时器：Dash 时长、Stomp 阶段都靠它）。")
bullet("OnContact(entity, other)：碰撞回调，由管理器把物理接触转发给当前状态（如 Walk 推刚体、Fall 抓墙）。")
bullet("静态工厂：CreateFromString(typeName) 用 Activator + Type.GetType 反射创建；CreateListFromStringArray 批量创建。")

h3("③ 管理器结构（EntityStateManager<T>）")
bullet("m_list（有序状态列表）+ m_states（Dictionary<Type, EntityState<T>>，O(1) 查状态）。")
bullet("current / last / index / lastIndex：last 记录上一个状态，供'回到上一个状态'类需求使用。")
bullet("InitializeStates：从 GetStateList() 建列表、按类型去重入字典、默认激活第一个状态。")
bullet("Step()：Time.timeScale > 0 时才驱动 current.Step(entity)（暂停时状态机整体冻结）。")
bullet("OnContact(Collider)：同样在 timeScale > 0 时转发给 current.OnContact(entity, other)。")

h3("④ 状态切换时序（三种 Change API）")
bullet("Change<TState>()：泛型，按类型查字典切换。")
bullet("Change(int to)：按列表索引切换，带越界保护。")
bullet("Change(EntityState<T> to)：实例切换，核心实现。")
para("核心时序（Change(EntityState<T> to)）：", bold=True, indent=0.6)
bullet("1. 校验：to != null && Time.timeScale > 0；")
bullet("2. current.Exit(entity) —— 先退出旧状态（清理：恢复皮肤偏移、停止协程、触发 onExit）；")
bullet("3. events.onExit.Invoke(current.GetType()) —— 向外广播退出（带状态类型）；")
bullet("4. last = current —— 记录旧状态；")
bullet("5. current = to；current.Enter(entity) —— 再进入新状态；")
bullet("6. events.onEnter.Invoke(current.GetType()) —— 广播进入（带状态类型）；")
bullet("7. events.onChange?.Invoke() —— 广播任意切换（无参数，动画状态机等监听它）。")
note("面试点：先 Exit 后 Enter、先事件后逻辑、时间缩放保护——这三条都能展开聊。")

h3("⑤ PlayerStateManager：Inspector 配置化")
bullet("在 Inspector 暴露状态类名字符串数组，运行时用 CreateListFromStringArray 反射创建。")
bullet("好处：加新状态 = 写一个类 + 拖进数组，不用改管理器代码；也方便按项目裁剪状态。")
bullet("风险：字符串改名/挪命名空间会失效（Type.GetType 返回 null），需异常保护；运行时反射有少量开销（仅创建一次，可接受）。")

# ---------------- 1.2 3C 体系 ----------------
h2("1.2 3C 体系：Character / Control / Camera")

h3("① Character（角色本体）")
bullet("Player : Entity<Player>，挂 CharacterController 做碰撞与移动。")
bullet("自研地面检测：SphereCast 向下扫 + EvaluateLanding 坡度校验（落地必须满足最大坡度，否则不算落地），比 CharacterController.isGrounded 更可控。")
bullet("速度分解：lateralVelocity（水平）/ verticalVelocity（垂直）分开管理，重力只改垂直分量。")
bullet("skin 皮肤偏移：碰撞体与模型用固定偏移（墙滑、爬杆、挂边时临时平移模型）；ResizeCollider 切换站立/蹲姿碰撞盒高度；canStandUp 检测头顶空间，防止蹲着站起来卡进墙里。")
bullet("unsizedPosition：不随碰撞盒缩放变化的基准位置，供相机、检测使用。")

h3("② Control（操作控制）")
bullet("PlayerInputManager：缓存 15 个 InputAction（Movement/Look/Jump/Crouch/Dash/Stomp/Spin/AirDive/Dive/Glide/Grind Brake/ReleaseLedge/Pause/Run/PickAndDrop）。")
bullet("十字死区：GetAxisWithCrossDeadZone 逐轴独立判断（|value| > deadzone 才有效），替代 Input System 默认圆形死区——斜向输入不丢灵敏度。")
bullet("跳跃缓冲：m_lastJumpTime 记录按下时间，GetJumpDown 在 0.15s 窗口内消费一次（缓冲 + 单次消费，避免一按触发多次跳跃）。")
bullet("方向锁定：LockMovementDirection(0.25s) 期间 GetMovementDirection 返回 zero（后空翻/墙跳锁定转向，防误操作）。")
bullet("相机相对移动：GetMovementCameraDirection = 输入方向 × Quaternion.AngleAxis(camera.eulerAngles.y, up)，W 永远朝屏幕前方。")
bullet("设备识别：IsLookingWithMouse 用 m_look.activeControl.device.name == \"Mouse\" 判断，决定相机旋转的时间因子。")

h3("③ Camera（摄像机）")
bullet("PlayerCamera（挂在 CinemachineVirtualCamera 上）+ Cinemachine3rdPersonFollow 第三人称跟随。")
bullet("详见 1.3 深度解析。")

# ---------------- 1.3 摄像机深度解析 ----------------
h2("1.3 摄像机深度解析（PlayerCamera.cs）")

h3("① 架构：动态跟随点")
bullet("Follow = 动态创建的 'Player Follower Camera Target' 空物体（m_target），LookAt = player.transform。")
bullet("为什么用中间点：相机目标位置/角度（yaw/pitch/distance）全由脚本计算后写入该点，Cinemachine 只负责最终插值渲染，把'逻辑'和'渲染'解耦。")
bullet("Reset()：m_cameraDistance = maxDistance；pitch = initialAngle(20°)；yaw = 玩家当前朝向；位置 = player.unsizedPosition + up × heightOffset；最后 m_brain.ManualUpdate() 强制立即生效（切场景/重生后不闪帧）。")

h3("② 参数总表（Inspector 可调）")
bullet("maxDistance = 15（最大拉距）；initialAngle = 20（初始俯仰）；heightOffset = 1（垂直偏移）")
bullet("verticalUpDeadZone = 0.15 / verticalDownDeadZone = 0.15：地面上下死区")
bullet("verticalAirUpDeadZone = 4 / verticalAirDownDeadZone = 0：空中上下死区")
bullet("maxVerticalSpeed = 10 / maxAirVerticalSpeed = 100：地面/空中最大垂直跟随速度")
bullet("canOrbit / canOrbitWithVelocity = true；orbitVelocityMultiplier = 5（速度驱动环绕倍率）")
bullet("verticalMaxRotation = 80 / verticalMinRotation = -20：俯仰角限制（抬头 80°、低头 20°）")

h3("③ 三个核心算法")
para("HandleOrbit() —— 手动环绕：", bold=True, indent=0.6)
bullet("输入 = player.inputs.GetLookDirection()（鼠标 x/z，或手柄十字死区后）。")
bullet("设备分叉：usingMouse ? Time.timeScale : Time.deltaTime——鼠标是'增量帧输入'乘 timeScale（与游戏节奏一致，暂停时也不转）；手柄摇杆是'持续输入'乘 deltaTime（与帧率无关，平滑）。")
bullet("m_cameraTargetYaw += direction.x × 倍率；m_cameraTargetPitch -= direction.z × 倍率（上推看天、下拉看地）。")
bullet("ClampAngle 限制在 [-20°, 80°]，防止相机穿地或翻过头。")

para("HandleVelocityOrbit() —— 速度驱动环绕（'跑动跟手'）：", bold=True, indent=0.6)
bullet("仅 player.isGrounded 时生效（空中禁止，防止跳跃中相机乱甩）。")
bullet("m_target.InverseTransformVector(player.velocity) 把世界速度转到相机本地系，取 localVelocity.x（横向分量）。")
bullet("m_cameraTargetYaw += localVelocity.x × orbitVelocityMultiplier × Time.deltaTime：横向跑动带动相机缓慢转向，营造跟手感。")

para("HandleOffset() —— 高度跟随（双层死区）：", bold=True, indent=0.6)
bullet("x/z 每帧直跟玩家；y 单独平滑。")
bullet("地面层：target.y 超出上次 ±0.15 才动，且每帧最多移动 maxVerticalSpeed × dt（10/秒）——小坡/抖动被吞掉，画面稳。")
bullet("空中层：向上死区 4（延迟跟随，跳得不够高相机不抬，保留地面视野）、向下死区 0（立刻跟随，坠落时相机马上压下去，防止玩家飞出屏幕）。")
bullet("空中向下跟随速度 100/秒远大于地面 10/秒，故意制造'快速下压'的节奏感。")

para("LateUpdate 顺序：HandleOrbit → HandleVelocityOrbit → HandleOffset → MoveTarget（写入 m_target + CameraDistance）。", bold=True, indent=0.6)
bullet("放 LateUpdate：等所有动画/物理/玩家位移完成后相机再动，保证不抖动。")

h3("④ 面试疑点：VerticalFollowingStates() 恒返回 true")
bullet("注释说'判断是否处于需要竖直跟随的状态（如游泳、爬墙、挂边）'，暗示本来要做状态白名单，但当前实现直接 return true——效果等价于'地面死区逻辑对所有情况生效'。")
bullet("可以聊：若按注释意图实现，应检查 player.stateManager.current 是否为 Swim/WallDrag/LedgeHanging 等类型并返回对应 bool；当前恒 true 属于'未完成的重构点'，也是加分项话题。")

# ---------------- 1.4 每个状态实现与事件判断 ----------------
h2("1.4 20 个状态的实现与事件判断（逐一拆解）")
note("每个状态按【进入条件 / OnEnter / OnStep 关键逻辑 / OnContact / 退出条件】展开，标注事件触发点。")

h3("① Idle 待机（默认状态）")
bullet("进入条件：初始状态；或 Walk/Brake 速度归零、Spin 结束落地、Crouch 松开等回到待机。")
bullet("OnEnter：无特殊初始化，状态机默认激活第一个状态即是 Idle。")
bullet("OnStep：Gravity（重力常开）→ SnapToGround（贴地）→ 事件判断链：GetJumpDown()→跳跃、速度 y<0→Fall、GetSpinDown()→Spin、GetPickAndDropDown()→拾取/投掷。")
bullet("OnContact：无（待机不处理碰撞）。")
bullet("退出条件：输入方向或速度 > 0 → Walk；按住 Crouch → Crouch。")
note("面试点：所有'常驻能力'（跳跃/旋转/拾取）都在 Idle 判断，体现'状态机每帧只做当前状态该做的事'。")

h3("② Walk 行走")
bullet("进入条件：Idle 收到移动输入，或从其他状态落地回到行走。")
bullet("OnStep：dot = Vector3.Dot(inputDirection, player.lateralVelocity)——判断输入方向与当前速度的夹角：dot ≥ brakeThreshold → Accelerate + FaceDirectionSmooth（同向加速转向）；否则 → Brake（反向转入刹车）。无输入 → Friction 摩擦减速至 0 → Idle。")
bullet("OnContact：PushRigidbody（推开可推物体）。")
bullet("退出条件：速度归零无输入 → Idle；反向输入 → Brake；起跳/坠落 → Fall。")
note("面试点：用 Dot 判断'同向还是反向'而不是简单地切状态，转向手感丝滑。")

h3("③ Brake 刹车（急停转向）")
bullet("进入条件：Walk 中输入与速度反向（dot < brakeThreshold）。")
bullet("OnEnter：无。")
bullet("OnStep：canBackflip && Dot(input, forward) < 0 && GetJumpDown() → Backflip（后空翻 + backflipBackwardTurnForce 向后转力，'反向跑动中跳跃自动后空翻'）；否则 SnapToGround + Jump + Fall + Decelerate 减速；速度归零 → Idle。")
bullet("OnContact：无。")
bullet("退出条件：速度归零 → Idle；跳跃 → Fall/Backflip。")

h3("④ Fall 下落（空中枢纽状态）")
bullet("进入条件：任何状态离开地面（Idle/Walk 坠落、跳跃结束、被击退等）。")
bullet("OnStep：Gravity + SnapToGround + FaceDirectionSmooth + AccelerateToInputDirection（空中可控）+ 事件判断链：GetJumpDown()→跳跃（土狼跳）、GetSpinDown()→Spin、GetPickAndDropDown()→拾取、GetDashDown()→Dash、GetAirDiveDown()→AirDive、GetStompDown()→Stomp、GetGlide()→Gliding、LedgeGrab 检测→LedgeHanging。")
bullet("OnContact：PushRigidbody + WallDrag（撞墙开始墙滑）+ GrabPole（碰到杆子可抓杆）。")
bullet("退出条件：落地 → Idle；或上述任一技能触发。")
note("面试点：Fall 是'空中能力分发中心'，事件判断最密集的状态，最能体现输入优先级设计。")

h3("⑤ Dash 冲刺")
bullet("进入条件：Fall/Idle/Walk 中 GetDashDown() 且技能可用。")
bullet("OnEnter：清空垂直速度（冲刺不保留升力）；lateralVelocity = forward × dashForce；OnDashStarted.Invoke()。")
bullet("OnStep：timeSinceEntered > dashDuration → 按地面/空中回 Walk 或 Fall（时间到自然结束）。")
bullet("OnExit：lateralVelocity = ClampMagnitude(topSpeed)（退出时把速度压回上限，防止冲量溢出）；OnDashEnded.Invoke()。")
bullet("OnContact：PushRigidbody + WallDrag + GrabPole。")
note("面试点：OnEnter 清速度 + OnExit 限速——'进入做瞬发、退出做收敛'的经典对称写法；冲刺时长用 timeSinceEntered 而非协程，简单可靠。")

h3("⑥ AirDive 空中俯冲")
bullet("进入条件：Fall/Spin/Backflip 中 GetAirDiveDown()。")
bullet("OnEnter：清垂直速度；lateralVelocity = forward × airDiveForwardForce；OnAirDive.Invoke()。")
bullet("OnStep：落地后不是急停，而是用 airDiveFriction 减速 + 输入转向（airDiveRotationSpeed）'俯冲滑行'；速度为 0 时垂直反弹 airDiveGroundLeapHeight → Fall。")
bullet("OnContact：仅空中分支 WallDrag / GrabPole（落地后不触发）。")
bullet("退出条件：滑行结束反弹 → Fall；或中途撞墙转墙滑。")
note("面试点：'落地不打断动作'——俯冲落地有一段滑行缓冲，打击感和手感的关键细节。")

h3("⑦ Stomp 踩踏（三段式计时器）")
bullet("进入条件：Fall/Spin/Backflip 中 GetStompDown()。")
bullet("OnEnter：清速度（悬停瞬间）+ OnStompStarted.Invoke()。")
bullet("OnStep：m_airTimer >= stompAirTime → m_falling = true + OnStompFalling.Invoke()（前段悬停、后段坠压）；下落时施加 stompDownwardForce 加速下砸；首次落地 → m_landed + OnStompLanding.Invoke()；落地停留 stompGroundTime 后以 stompGroundLeapHeight 反弹 → Fall。")
bullet("OnExit：OnStompEnding.Invoke()。")
bullet("OnContact：无（落点判定在 Step 内）。")
note("面试点：OnStompStarted/Falling/Landing/Ending 四段事件与 m_airTimer/m_groundTimer/m_falling/m_landed 四个字段一一对应，动画/音效/震屏各挂一段，是'状态内子阶段'的典型实现。")

h3("⑧ Gliding 滑翔")
bullet("进入条件：Fall/Backflip 中按住 Glide。")
bullet("OnEnter：清垂直速度（滑翔开始不坠）+ OnGlidingStart.Invoke()。")
bullet("OnStep：HandleGlidingGravity（glidingGravity 缓降 + glidingMaxFallSpeed 限速，替代普通重力）；Accelerate(inputDirection, glidingTurningDrag, airAcceleration, topSpeed) 空中转向。")
bullet("OnContact：WallDrag + GrabPole。")
bullet("退出条件：落地 → Idle + OnGlidingStop.Invoke()；松开 Glide → Fall + OnGlidingStop.Invoke()。")
note("面试点：'缓降 + 限速'两个参数即可做出滑翔手感；OnGlidingStart/Stop 配对事件驱动翅膀动画。")

h3("⑨ WallDrag 墙壁下滑")
bullet("进入条件：Fall 中撞墙（SphereCast/CapsuleCast 检测墙）。")
bullet("OnEnter：ResetJumps + ResetAirSpins + ResetAirDash（重置空中技能，贴墙刷新能力）；清速度；FaceDirection(lastWallNormal 水平分量)（面朝墙）；皮肤偏移 wallDragSkinOffset（模型贴墙平移）。")
bullet("OnExit：恢复皮肤偏移 + 解除父子（皮肤挂墙逻辑清理）。")
bullet("OnStep：墙滑重力 wallDragGravity（比普通重力小，缓落）+ wallDragMaxFallSpeed 限速。")
bullet("退出条件：落地 → Idle；!CapsuleCast(墙方向) → Idle（墙没了）；GetJumpDown() → LockMovementDirection + DirectionalJump(forward, wallJumpHeight, wallJumpDistance) → Fall（墙跳：垂直弹 + 水平推离）。")
note("面试点：'贴墙刷新跳跃'是平台跳跃的定番设计（壁跳连跳）；DirectionalJump 返回的是速度向量而不是直接改位移，保持运动学统一。")

h3("⑩ PoleClimbing 爬杆")
bullet("进入条件：Fall 中 GrabPole 检测命中杆子。")
bullet("OnEnter：重置技能；pole.GetDirectionToPole(out m_collisionRadius)（计算杆心方向与半径）；皮肤偏移 poleClimbSkinOffset。")
bullet("OnStep：面向杆；绕杆 lateralVelocity = right × input.x × climbRotationSpeed；上下输入 climbUpSpeed / climbDownSpeed；跳离 DirectionalJump(-poleDirection, poleJumpHeight, poleJumpDistance) → Fall；贴杆约束 ClampPointToPoleHeight（防止脱离杆范围）。")
bullet("OnContact：无。")
bullet("退出条件：落地 → Idle；跳离 → Fall。")
note("面试点：GetDirectionToPole 输出半径——'拿方向的同时把几何尺寸也拿出来'，绕杆运动学的基础。")

h3("⑪ LedgeHanging 挂边（双重检测）")
bullet("进入条件：Fall 中双重检测全部命中——侧面 SphereCast（从胸腹高度向前扫墙）+ 顶端 Raycast（从头顶上方往下扫边缘），两者都命中才允许悬挂（防止'贴墙假挂'和'在边缘下方穿模悬挂'）。")
bullet("OnEnter：OnLedgeGrabbed.Invoke()；ledgeHeight = topHit.y - 角色半高（精确落位）；ClearParentRoutine 延迟 0.25s 设父子（m_keepParent 时跳过，防瞬移抖动）。")
bullet("OnStep：横向移动前先 Raycast 确认旁边仍有墙，没有就松手。")
bullet("退出条件：GetReleaseLedgeDown() → Fall（主动松手）；跳跃 → Fall；翻越 input.z > 0 && canClimbLedges && 层掩码 && FitsIntoPosition → LedgeClimbing + OnLedgeClimbing.Invoke()；任一检测失败 → Fall。")
bullet("OnExit：ResetSkinParent + StopCoroutine（清理延迟父子逻辑）。")
note("面试点：双重检测 + 翻越前 FitsIntoPosition（头顶空间检查）——挂边/翻越是平台跳跃最容易出 bug 的地方，这个状态最值得展开。")

h3("⑫ LedgeClimbing 攀爬翻越")
bullet("进入条件：LedgeHanging 中满足翻越条件。")
bullet("OnEnter：启动协程 SetPositionRoutine——两段 Lerp：垂直上升半程 → 水平移动半程；目标位置 = height + contactOffset（垂直落位）、forward × radius × 2（水平越到台面上）。")
bullet("OnStep：协程驱动，状态本身无逻辑。")
bullet("OnExit：ResetSkinParent + StopCoroutine。")
bullet("退出条件：协程完成 → Idle（站上平台）。")
note("面试点：'用协程做动画化位移'与'逐帧速度积分'是两种运动学写法，攀爬这类固定轨迹动作用协程更直观。")

h3("⑬ RailGrind 轨道滑行（Spline）")
bullet("进入条件：落到 Spline 轨道上。")
bullet("OnEnter：UseCustomCollision = true（开启自定义碰撞模式，切到轨道碰撞）；onRails 标记。")
bullet("OnStep：SplineUtility.GetNearestPoint（找最近点）/ EvaluateTangent（当前切线方向，滑行方向）/ EvaluateUpVector（轨道法线，贴轨朝向）；m_backwards 判断（朝前滑还是倒滑，方向为负则翻转）；坡度速度影响：下坡 slopeDownwardForce × factor 加速、上坡 slopeUpwardForce × factor 减速；HandleDeceleration：canGrindBrake && GetGrindBrake → grindBrakeDeceleration（刹车减速）；HandleDash：canGrindDash && GetDashDown && grindDashCoolDown 冷却 → grindDashForce + OnDashStarted.Invoke()（轨道冲刺）。")
bullet("OnContact：无。")
bullet("退出条件：!onRails → Fall（脱离轨道）。")
note("面试点：'轨道 = Spline 数学'而非碰撞体拼路——GetNearestPoint/EvaluateTangent/EvaluateUpVector 三件套是 Spline 运动的标准用法；斜坡加减速是手感差异点。")

h3("⑭ Swim 游泳")
bullet("进入条件：进入水体（onWater）。")
bullet("OnEnter：velocity ×= waterConversion（入水缓冲，把速度折算进水中）。")
bullet("OnStep：浮力 waterUpwardsForce（向上顶）；isGrounded 时清垂直速度（水底不弹跳）；超出水面（头上无水）→ 垂直速度归零 + GetJumpDown() → waterJumpHeight 跳出 → Fall（水上跳跃出水）；GetDive() 按住 → 潜水 swimDiveForce；无输入 → swimDeceleration 减速。")
bullet("OnContact：无。")
bullet("退出条件：!onWater → Walk（离开水体）。")
note("面试点：'入水速度折算'防止高速入水瞬移；'出水跳跃'与'潜水'共用 Dive 键的不同按住语义（IsPressed）。")

h3("⑮ Spin 旋转攻击")
bullet("进入条件：GetSpinDown()（地面或空中）。")
bullet("OnEnter：空中给 airSpinUpwardForce（空中旋转有轻微升力补偿）；OnSpin.Invoke()。")
bullet("OnStep：Gravity + SnapToGround + AirDive + StompAttack + AccelerateToInputDirection（旋转中可移动/可衔接其他技能）。")
bullet("OnContact：无（攻击判定走碰撞体）。")
bullet("退出条件：timeSinceEntered >= spinDuration → 地面回 Idle、空中回 Fall。")
note("面试点：旋转状态内仍开放 AirDive/Stomp 入口，形成'技能链'；时长用 timeSinceEntered 保证与帧率无关。")

h3("⑯ Backflip 后空翻")
bullet("进入条件：Brake 中反向 + 跳跃（canBackflip && Dot(input, forward) < 0 && GetJumpDown()）。")
bullet("OnEnter：SetJumps(1)（补回一次跳跃，空中还能操作）；OnJump.Invoke()（算一次跳跃，动画/音效联动）；backflipLockMovement → LockMovementDirection()（锁定移动输入，防止空中乱飘）。")
bullet("OnStep：backflipGravity（后空翻专用重力，起跳更高）+ BackflipAcceleration（向后加速）。")
bullet("OnContact：PushRigidbody + WallDrag + GrabPole。")
bullet("退出条件：落地清速度 → Idle；下落中（y < 0）可衔接 Spin / StompAttack / AirDive / Glide。")
note("面试点：SetJumps(1) 是'技能链设计'的妙笔——后空翻结束玩家仍有一次跳跃能力兜底，挫败感最低。")

h3("⑰ Crouch 蹲下")
bullet("进入条件：Idle/Walk 中按住 Crouch。")
bullet("OnEnter：ResizeCollider(crouchHeight)（碰撞盒压矮）。")
bullet("OnExit：ResizeCollider(originalHeight)（恢复，canStandUp 校验头顶空间）。")
bullet("OnStep：Gravity + SnapToGround + Fall + Decelerate(crouchFriction)（蹲姿滑行小）。")
bullet("退出条件：按住蹲 或 !canStandUp 时——有输入且未持物且速度为 0 → Crawling；GetJumpDown() → Backflip（蹲跳 = 后空翻）；否则（松开且 canStandUp）→ Idle。")
note("面试点：蹲下走路自动转爬行、蹲跳转后空翻——一个 Crouch 键串联三个状态的输入分支。")

h3("⑱ Crawling 爬行")
bullet("进入条件：Crouch 中满足'有输入 + 未持物 + 速度为 0'。")
bullet("OnEnter/OnExit：与 Crouch 相同的 ResizeCollider 压矮/恢复。")
bullet("OnStep：有输入 → CrawlingAccelerate + FaceDirectionSmooth（低速爬行）；无输入 → Decelerate(crawlingFriction)。")
bullet("OnContact：WallDrag（爬行中贴墙转墙滑）。")
bullet("退出条件：松开 Crouch 且 canStandUp → Idle。")

h3("⑲ Hurt 受伤")
bullet("进入条件：受击（碰撞伤害，OnHurt.Invoke() 由外部触发）。")
bullet("OnStep：Gravity（正常重力坠落）。")
bullet("退出条件：isGrounded && verticalVelocity.y <= 0 → health.current > 0 → Idle；health.current <= 0 → Die。")
note("面试点：受伤无敌帧/击退不在状态内做，状态只负责'受击后落地'这一个职责——单一职责原则的示范。")

h3("⑳ Die 死亡")
bullet("进入条件：Hurt 后血量归零（或直接致死）。")
bullet("OnEnter：OnDie.Invoke()（死亡事件：动画/音效/UI 结算）。")
bullet("OnStep：Gravity + Friction + SnapToGround（尸体自然落地）。")
bullet("退出条件：无（终态，重生走场景/存档系统接管）。")
note("面试点：终态不设退出，死亡流程交给 Game/存档系统，状态机保持纯净。")

# ---------------- 1.5 事件体系总表 ----------------
h2("1.5 事件体系总表（事件判断一览）")

h3("① PlayerEvents：19 个 UnityEvent（表现层解耦）")
bullet("动作类：OnJump / OnSpin / OnBackflip / OnAirDive（一次性动作：动画/音效/震屏）")
bullet("伤害类：OnHurt / OnDie（受击反馈、死亡结算）")
bullet("投掷类：OnPickUp / OnThrow（拾起/抛出物体）")
bullet("踩踏四段：OnStompStarted / OnStompFalling / OnStompLanding / OnStompEnding（各自对应动画与震屏）")
bullet("边缘两段：OnLedgeGrabbed / OnLedgeClimbing（抓住边缘、开始翻越）")
bullet("滑翔配对：OnGlidingStart / OnGlidingStop（翅膀展开/收起）")
bullet("冲刺配对：OnDashStarted / OnDashEnded（残影特效开关）")
bullet("设计意图：状态只负责逻辑，事件把'表现'（动画/音效/VFX/UI）完全解耦到外部监听，Inspector 里直接拖绑定。")

h3("② 状态机事件（EntityStateManagerEvents）")
bullet("onEnter(Type) / onExit(Type)：状态进出广播，携带状态类型——动画状态机、音效系统按状态类型切换。")
bullet("onChange()：任意状态切换广播——全局监听（如 HUD 状态提示、调试面板）。")
bullet("状态自身 onEnter/onExit（EntityState 上的 UnityEvent）：面向单状态的外部绑定。")

h3("③ 输入判断 API 对照表（PlayerInputManager）")
bullet("GetJumpDown()：跳跃缓冲（0.15s 窗口内消费一次）——'按早了也能跳'。")
bullet("GetJumpUp()：WasReleasedThisFrame——可变跳跃高度（松键截断上升）。")
bullet("WasPressedThisFrame 系：GetDashDown / GetStompDown / GetSpinDown / GetAirDiveDown / GetReleaseLedgeDown / GetPauseDown / GetPickAndDropDown——单帧触发型操作。")
bullet("IsPressed 系：GetDive / GetGlide / GetGrindBrake / GetCrouchAndCraw / GetRun——按住持续型操作。")
bullet("GetLookDirection()：鼠标直读 / 手柄十字死区；IsLookingWithMouse()：activeControl.device.name == \"Mouse\"。")
bullet("GetMovementCameraDirection()：输入 × 相机 Yaw 旋转 → 世界方向。")

# =====================================================================
# 第二部分 模拟面试 Q&A
# =====================================================================
h1("第二部分  模拟面试 Q&A（含参考答案）")
note("共 34 题：状态机架构 8 题 / 3C 6 题 / 摄像机 7 题 / 状态实现细节 8 题 / 事件判断 3 题 / 开放题 2 题。")

# ---------------- 2.1 状态机架构 ----------------
h2("2.1 状态机架构类")

q("Q1：你的状态机为什么设计成四层泛型？EntityState<T> 里的 T : Entity<T> 约束是什么意思？")
a("四层分别是：EntityState<T>（单状态基类）、PlayerState（玩家状态中间层）、EntityStateManager<T>（状态管理器）、PlayerStateManager（玩家具体状态机）。T : Entity<T> 是 CRTP（奇异递归模板）模式，好处是状态能直接拿到具体实体类型的强类型引用，调用 player.velocity、player.inputs 不需要转型，也没有 string 查找开销。泛型化让同一套状态机框架同时服务 Player 和 Enemy——敌人状态机继承 EntityStateManager<T> 就能复用切换、事件、计时全部机制。")

q("Q2：状态切换的完整时序是什么？为什么先 Exit 再 Enter？Enter 里再调用 Change 会发生什么？")
a("Change(to) 的时序：校验 to 非空且 timeScale>0 → current.Exit(entity) 触发旧状态清理 → events.onExit.Invoke(旧类型) 广播 → last = current → current = to → current.Enter(entity) 初始化新状态 → events.onEnter.Invoke(新类型) 广播 → events.onChange 广播。先 Exit 再 Enter 保证旧状态的资源（皮肤偏移、协程、父子关系）先释放，新状态再申请，不会出现'新状态进来时旧状态的清理还挂着'。Enter 里再调 Change 会递归切换：新状态的 Enter 没执行完又触发退出，时序上表现为'瞬间跳过新状态'。本项目的 Enter 都是同步初始化，不会这么写；如果真需要，应该在 Enter 尾部或下一帧再切。")

q("Q3：状态为什么设计成纯 C# 类而不是 MonoBehaviour？反射创建有什么利弊？")
a("纯 C# 类的好处：1）状态是数据+逻辑的轻量对象，不需要挂 GameObject；2）管理器统一控制生命周期，状态之间不互相引用；3）可以脱离场景单元测试；4）避免 20 个状态 20 个组件的开销。反射创建（Inspector 里配类名字符串数组 + Activator）的利：加状态不改管理器代码，配置化裁剪；弊：字符串改名/挪命名空间会导致 Type.GetType 返回 null，需要防御；创建发生在 Start 一次，开销可忽略。")

q("Q4：last 和 index/lastIndex 有什么用途？项目中哪里用到了？")
a("last 保存上一个状态实例，典型场景：切到临时状态（如 Hurt）后需要回到之前的状态；还有 'state == last && state == X' 这种成对判断（如跳跃后回到 Fall 不触发重复落地逻辑）。index/lastIndex 是状态在列表中的位置，用于需要顺序语义的地方（比如动画索引、调试显示）。本项目 index 暴露了但主要靠类型字典查询，index 更多是调试和 Inspector 展示用。")

q("Q5：为什么把 Time.timeScale > 0 的判断放在管理器而不是每个状态里？")
a("统一收口：Step()、Change()、OnContact() 三处都做了 timeScale 判断，保证暂停时整个状态机静止——不驱动、不切换、不处理碰撞。如果放到每个状态里，20 个状态都要写一遍且容易漏；管理器收口后新增状态自动继承暂停语义。另外这也让'暂停菜单'的实现变简单：改 timeScale 即可，状态机完全不用动。")

q("Q6：OnContact 是干什么的？为什么碰撞要转发给当前状态而不是在 Player 里统一处理？")
a("OnContact(entity, other) 是状态机的碰撞入口：物理层（Player 的 OnControllerColliderHit/Trigger 回调）把撞到的 Collider 交给管理器，管理器转发给当前状态。这样'碰撞的响应策略'由状态决定：Walk 撞到可推物体会 PushRigidbody，Fall 撞墙会转 WallDrag，爬行撞墙转墙滑——同一碰撞不同状态不同响应，是状态机'把行为按状态分离'的体现。")

q("Q7：这个状态机要套到敌人身上，你觉得需要改什么？")
a("框架零改动：敌人只需 1）继承 EntityState<T> 写自己的状态；2）继承 EntityStateManager<T> 实现 GetStateList() 和 InitializeEntity()；3）敌人输入源换成 AI（NavMeshAgent 决策或行为树），把移动指令喂给状态需要的接口。如果要共享 Player 的移动能力（Accelerate 等），可以把运动学函数下沉到 Entity 基类或单独的 MovementHelper。这正体现了泛型状态机的可复用性。")

q("Q8：状态机的状态列表里 Idle 必须在第一个吗？为什么不支持任意初始状态？")
a("当前实现 InitializeStates 默认激活 m_list[0]，所以约定第一个是 Idle。严格说可以加一个 '初始状态名' 配置项让策划指定，这是可改进点。面试可以主动提：如果是我重构，会在 PlayerStateManager 里暴露 initialStateName 字段，InitializeStates 时按名字查字典激活，兼顾灵活性和现有配置化风格。")

# ---------------- 2.2 3C 类 ----------------
h2("2.2 3C 体系类")

q("Q9：你怎么理解 3C？项目里 3C 是怎么划分的？")
a("3C 指 Character（角色）、Control（操作）、Camera（相机），是动作游戏的核心三要素。项目里：Character = Player/Entity<T>，负责运动学（CharacterController 位移、自研地面检测、速度分解、重力）；Control = PlayerInputManager，负责把原始输入加工成语义（十字死区、跳跃缓冲、方向锁定、相机相对方向）；Camera = PlayerCamera + Cinemachine，负责视角（第三人称跟随、环绕、动态死区）。三者通过状态机粘合：状态读 Control 的输入，写 Character 的速度，事件通知 Camera 和表现层。")

q("Q10：为什么用 CharacterController 而不是 Rigidbody 做移动？")
a("这个项目是平台跳跃，移动是'运动学控制'而非'物理模拟'：我们手写重力、加速度、摩擦，手感参数全部可见可调（PlayerStats），CharacterController 只提供碰撞（Move 会沿碰撞面滑动），物理行为完全由自己掌控。Rigidbody + 力适合物理驱动（推箱子、爆炸），但手感调优困难、与帧率耦合。代价是自研地面检测（SphereCast + 坡度校验）和移动平台交互需要自己处理，复杂度转移到 Character 层。")

q("Q11：自研 SphereCast 地面检测比 CharacterController.isGrounded 好在哪？EvaluateLanding 是做什么的？")
a("CharacterController.isGrounded 是引擎内部一步的状态，不可控、有滞后；自研 SphereCast 可以从脚底往下扫，拿到法线、距离，并且可以自己做'坡度校验'（EvaluateLanding）：只有法线夹角在最大坡度内才算'落地'。这样陡坡上角色会继续滑落而不是被当成平地，落地判定可以逐参数调（检测距离、坡度上限），是平台跳跃'判定可控性'的关键。")

q("Q12：土狼跳、跳跃缓冲、可变跳跃高度分别怎么实现的？")
a("三个都是'输入宽容度'设计：土狼跳——离开地面后一小段时间内仍允许跳跃（Fall 状态里保留跳跃判断 + 离开地面时间戳）；跳跃缓冲——GetJumpDown 记录按下时间，0.15s 窗口内落地也能消费（m_lastJumpTime 非空且超时前返回 true 并置空，保证只消费一次）；可变跳跃高度——按下时给大初速，GetJumpUp（WasReleasedThisFrame）提前截断上升速度，按得久跳得高。三个合起来手感就很'跟手'。")

q("Q13：十字死区和 Input System 默认圆形死区有什么区别？为什么自己写？")
a("圆形死区按向量长度判断：|xy| < deadzone 归零，斜向输入小角度时会被误伤；十字死区逐轴独立判断：|x| 和 |y| 各自超阈值才保留，斜向小输入不丢。另外我重写了 RemapToDeadzone 把越过死区的部分重新映射回 0-1，避免'刚过死区就跳变'。对于平台跳跃这种'方向即精度'的操作，十字死区更合适。")

q("Q14：LockMovementDirection 是做什么的？哪些状态用到了？")
a("它设置 m_movementDirectionUnlockTime = Time.time + duration，期间 GetMovementDirection 返回 zero。用途是'技能瞬间不让你跑偏'：后空翻（Backflip）进入时锁定 0.25s，防止空中乱飘；墙跳（WallDrag 跳离）时锁定，保证跳离方向是干净的墙法线方向而不是玩家摇杆方向。本质是'输入打断'——在特定动作期间屏蔽移动轴。")

doc.add_page_break()

# ---------------- 2.3 摄像机类 ----------------
h2("2.3 摄像机类")

q("Q15：为什么相机的 Follow 是一个动态跟随点而不是玩家本体？")
a("把'逻辑'和'渲染'解耦：脚本算出目标位置/角度（yaw、pitch、distance、height）写入 m_target，Cinemachine 只负责从这个点做最终插值渲染。好处：1）相机参数（死区、限速、环绕）全部可脚本控制，不依赖 Cinemachine 的硬编码行为；2）Reset 时可以立刻把跟随点放到正确位置再 ManualUpdate，重生/切场景不闪帧；3）玩家碰撞盒变化（蹲下 ResizeCollider）不影响跟随点，用 unsizedPosition 保持稳定。")

q("Q16：HandleOrbit 里鼠标乘 Time.timeScale、手柄乘 Time.deltaTime，为什么不同？")
a("鼠标移动量是'每帧增量'（delta），它本身不受帧率影响，直接加到角度上即可；乘 timeScale 是为了和游戏节奏同步——暂停（timeScale=0）时鼠标转动被锁住，符合直觉。手柄摇杆是'持续位置'输入，必须乘 deltaTime 才能得到与帧率无关的角速度。这是输入设备语义差异（增量 vs 绝对量）在相机上的典型处理。")

q("Q17：空中向上死区 4、向下死区 0 分别是什么含义？为什么这么设计？")
a("空中向上死区 4：玩家跳到头顶 4 米以内，相机高度不动——小跳不惊动相机，保留地面视野，避免镜头跟着每跳抖一下；向下死区 0：玩家一坠落相机立刻下压，配合 maxAirVerticalSpeed=100 的快速跟随，保证角色始终在画面内不飞出屏幕。这是'延迟跟随（向上）+ 紧追（向下）'的不对称设计，是动作游戏相机的常见手法。")

q("Q18：HandleVelocityOrbit 为什么只在 isGrounded 时生效？")
a("它把玩家的横向速度转成相机 Yaw 增量（跑动跟手）。空中如果还转，玩家跳跃时的水平速度会持续带动镜头旋转，空中战斗/连招时镜头会失控乱甩。限定地面后：镜头在跳跃中保持稳定，落地再跟手。另外用 InverseTransformVector 取本地 x 分量，只取'相对相机前方的横向'，前进后退不影响 Yaw。")

q("Q19：VerticalFollowingStates() 恒返回 true，你怎么评价？如果重构你会怎么写？")
a("从注释看，它本意是'游泳/爬墙/挂边等状态用地面死区逻辑'，但实现直接 return true，等于所有状态都用地面死区——这可能是早期简化，也可能是个 bug（游泳时镜头该不该用 0.15 死区？挂边上下时镜头是否该快速跟随？）。重构方案：把状态机当前状态类型传进来做白名单，如 current 是 Swim/WallDrag/LedgeHanging 时返回 true，其余走空中逻辑；或者干脆把地面/空中的分支逻辑提取成可配置参数。")

q("Q20：为什么相机逻辑放 LateUpdate？顺序是怎么排的？")
a("LateUpdate 在 Update 和物理之后执行，此时玩家位移、动画、物理都已经结算，相机再跟随不会产生一帧延迟的抖动（如果放 Update，可能拍到玩家上一帧的位置）。顺序：HandleOrbit（输入环绕）→ HandleVelocityOrbit（速度环绕）→ HandleOffset（高度跟随）→ MoveTarget（写入目标点）。先算输入再算速度、最后写位置，保证同一帧内多个叠加效果按正确顺序合成。")

q("Q21：Reset() 里为什么要 m_brain.ManualUpdate()？")
a("Cinemachine 默认在 LateUpdate 自动更新，但 Reset 可能发生在任意时机（切场景、重生、换目标）。手动调 ManualUpdate 强制相机立即重算到新位置，避免玩家先看到'旧位置闪一帧再跳过去'。配合 Reset 里同时复位 distance/pitch/yaw/position 四个状态量，实现'瞬间归位'。")

# ---------------- 2.4 状态实现细节类 ----------------
h2("2.4 状态实现细节类")

q("Q22：Stomp 为什么拆四个事件？状态内部的阶段怎么管理？")
a("Stomp 有清晰的子阶段：起跳悬停（Started）→ 开始下坠（Falling）→ 砸地（Landing）→ 反弹结束（Ending），四个阶段各自触发对应事件，动画/音效/震屏可以分别挂——砸地那一下是最重要的打击反馈，单独拆出来才能精确触发。内部用 m_airTimer（悬停计时）、m_falling（是否已下坠）、m_groundTimer（落地停留计时）、m_landed（是否已落地）四个字段配合 timeSinceEntered 驱动状态转移，比在 Update 里写一堆 if 分支可读性好得多。")

q("Q23：LedgeHanging 为什么需要双重检测？只用一个 Raycast 不行吗？")
a("挂边要同时确认两件事：1）面前有墙（侧面 SphereCast 从胸腹高度向前扫，确认角色贴墙）；2）墙顶有可抓的边缘（顶端 Raycast 从头顶上方往下扫，确认边缘位置）。只做 Raycast：角色贴墙但边缘在头顶上方时，会悬挂在'错误高度'；只做 SphereCast：在边缘下方穿模处也可能挂上。双重检测 + ledgeHeight = topHit.y - 半高 的落位计算，才能保证'挂在正确的边缘上'。另外翻越前还要 FitsIntoPosition 检查头顶空间，防止翻到墙里。")

q("Q24：WallDrag 的皮肤偏移是什么？为什么要临时改模型位置？")
a("皮肤偏移是把模型（皮肤）相对碰撞体沿墙法线方向平移 wallDragSkinOffset 的小距离，让模型看起来'贴住墙'而不是和墙重叠/悬空。进入 WallDrag 时偏移，OnExit 时必须恢复偏移并解除父子关系（ClearParentRoutine 设过父级），否则模型会保持歪斜。这是'碰撞体与表现分离'的典型处理：碰撞体不能动（动了会破坏物理），只能动视觉层。")

q("Q25：Dash 为什么 OnEnter 清垂直速度、OnExit 还要 ClampMagnitude？")
a("OnEnter 清垂直速度：冲刺是纯水平爆发，如果保留下落/上升速度，冲刺轨迹会带弧线，破坏'直线突进'的手感。OnExit 的 ClampMagnitude(topSpeed)：冲刺速度（dashForce）通常大于行走上限 topSpeed，退出时如果不压回上限，玩家会带着冲刺速度进入 Walk，导致'刹不住车'的漂移。进入清、退出限，是状态速度交接的标准姿势。")

q("Q26：RailGrind 为什么用 Unity Splines？")
a("轨道是一条连续曲线，用 Spline 存储比用碰撞体拼路更精确：SplineUtility.GetNearestPoint 找最近点保证玩家始终在轨上，EvaluateTangent 提供滑行方向（切线），EvaluateUpVector 提供贴轨姿态。m_backwards 标记处理反向滑行（切线方向与运动方向相反时翻转）。斜坡加减速（slopeDownwardForce/slopeUpwardForce × factor）让上下坡有速度变化，轨道冲刺（HandleDash + 冷却）增加操作深度。")

q("Q27：AirDive 落地后为什么还能滑动？")
a("俯冲落地是'攻击性动作'，如果落地瞬间急停，打击感会变成撞墙感。所以落地后保留速度，用 airDiveFriction（很小的摩擦）慢慢减速，期间还能用 airDiveRotationSpeed 转向——玩家砸到地面后有一段'滑行缓冲'，速度归零时再垂直反弹 airDiveGroundLeapHeight 回到 Fall。这段滑行让俯冲从'落下'变成'砸地+滑铲'，是手感打磨的细节。")

q("Q28：Crouch 里的 ResizeCollider 和 canStandUp 分别解决什么问题？")
a("ResizeCollider：蹲下时把 CharacterController 高度压矮（crouchHeight），否则矮通道过不去，也影响碰撞盒中心位置；OnExit 恢复原高度。canStandUp：起立前检测头顶空间，头顶有障碍物时不恢复高度——否则角色会'站起来卡进天花板'，物理系统会强制挤压导致穿模。这两个配合，蹲/起就是安全的。")

q("Q29：Backflip 的 SetJumps(1) 和 LockMovementDirection 是什么用意？")
a("SetJumps(1)：后空翻本身消耗了跳跃次数（OnJump 也触发了），补回一次让玩家落地前还有一次二段跳/空中操作的机会，'技能链不打断'，挫败感最低；LockMovementDirection：后空翻是固定轨迹动作，进入瞬间锁定移动输入 0.25s，防止玩家摇杆乱动导致后空翻方向漂移。一个给能力、一个锁输入，两个方向都是为了'动作可控'。")

# ---------------- 2.5 事件判断类 ----------------
h2("2.5 事件判断类")

q("Q30：GetJumpDown 的跳跃缓冲为什么是'消费一次'？如果落地帧直接读 WasPressedThisFrame 会怎样？")
a("m_lastJumpTime 在按下时记录，GetJumpDown 在 0.15s 窗口内第一次调用返回 true 并置空——保证一次按下只触发一次跳跃。如果直接读 WasPressedThisFrame：玩家在落地前 0.15s 按跳（空中）会被 Fall 状态消费；如果 Fall 不消费，落地帧又触发一次，造成'空中按一次、落地再跳一次'的双跳 bug。缓冲的价值：把'物理上还没落地'的输入'延迟兑现'，兑现后立即作废。")

q("Q31：IsLookingWithMouse 用 activeControl.device.name 判断，activeControl 为 null 时会怎样？")
a("activeControl 为 null（没有活跃控制，比如刚切设备的一帧）时返回 false，走手柄分支——安全兜底。判断方式是 Input System 的 device.name 字符串比较，简单但脆（设备名可能随驱动变化）；更稳的方案是判断 device 是否为 Mouse 类型（device is Mouse），面试可以提这个改进点。")

q("Q32：PlayerEvents（19 个）和状态机 onEnter/onExit 事件有什么区别？各用在哪？")
a("维度不同：onEnter/onExit 是'状态维度'（携带状态类型，切换时广播），适合动画系统按状态切换、调试面板跟踪；PlayerEvents 是'行为维度'（具体动作事件：OnJump/OnStompLanding/OnDashStarted），适合动画/音效/VFX 绑定具体动作瞬间。前者'切到 X 状态'，后者'做了 X 动作'——Stomp 的 Landing 就比'切回 Fall'更精确地表达'砸到地了'。两个配合：状态机驱动宏观流程，PlayerEvents 驱动微观表现。")

# ---------------- 2.6 开放题 ----------------
h2("2.6 开放题")

q("Q33：如果让你给这个角色加一个'冲刺跳（Dive 跳）'技能，你会怎么设计？会动哪些文件？")
a("设计思路：1）新状态类 DiveJumpPlayerState : PlayerState，OnEnter 清垂直速度 + 斜向速度向量（forward + up 组合）并触发事件；2）在 PlayerStateManager 的 Inspector 状态数组末尾加类名，无需改管理器代码；3）入口：Fall/Idle 里判断 GetDive() && GetJumpDown() 组合（复用现有输入），或者直接在 Fall 的入口链加一个分支；4）事件：复用 OnAirDive 或加 OnDiveJump（若需单独表现）；5）调参：斜向速度、落地减震系数进 PlayerStats（ScriptableObject）。动的东西：一个新状态类 + 入口一行判断 + 配置数组一项，框架零侵入——这就是这套状态机的可扩展性。")

q("Q34：线上反馈'跳跃偶尔没触发'，你怎么定位？说排查思路。")
a("按层排查：1）输入层——是不是跳跃缓冲被其他状态消费了（GetJumpDown 消费一次的特性），用 Debug.Log 打 m_lastJumpTime 和消费点；2）状态层——当前状态有没有走跳跃分支（Idle/Walk/Fall 各有 Jump 判断，但 Spin/Gliding 等状态没有），用状态机 onEnter 日志确认切到哪了；3）地面检测层——SphereCast 检测距离/坡度参数是不是太苛刻，落地瞬间 isGrounded 为 false 导致跳不出（土狼跳窗口是否覆盖）；4）帧率层——低帧率下 WasPressedThisFrame 可能跨帧丢失。排查顺序：先复现（给日志/断点），再二分输入→状态→物理，最后查参数配置。")

# =====================================================================
# 结尾
# =====================================================================
para("—— 全文完 ——", bold=True, color=BLUE)
note("注：本文档全部内容基于 Demo 项目（PLAYER TWO/Platformer Project）真实源码归纳；面试时建议结合具体代码行/参数展开，更能体现'自己写的项目自己清楚'。")

doc.save(DOC_PATH)
print("已生成:", DOC_PATH)
