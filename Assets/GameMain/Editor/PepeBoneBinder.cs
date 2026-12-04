using UnityEditor;
using UnityEngine;
using System.Collections.Generic;
using System.Linq;


/// <summary>
/// PePe 手办骨骼绑定工具
/// 功能：把无骨骼的静态手办模型（佩佩手办_重绘.fbx）的各个部件网格，
/// 转换为 SkinnedMeshRenderer 并刚性绑定到 f_1 模型的 DEF- 骨骼上，
/// 使手办能够直接使用 f_1 的 Humanoid Avatar 播放动画（部件级跟随运动）。
///
/// 原理：
///   1. 每个部件在绑定瞬间保留其世界矩阵 M_part
///   2. 目标骨骼世界矩阵为 M_bone
///   3. bindPose = M_bone⁻¹ * M_part（顶点全部绑定该骨骼，权重 1.0）
///   4. 静止时顶点世界位置 = M_bone * bindPose * v = M_part * v，视觉完全不变；
///      骨骼动画驱动后，部件随骨骼刚性运动
/// </summary>
public class PepeBoneBinderWindow : EditorWindow
{
    // ---------- 默认资源路径 ----------
    const string k_DefaultF1Path = "Assets/characters_5_02/Meshes/f_1.fbx";
    const string k_DefaultPepePath = "Assets/Resources/佩佩手办最终版_by_钢板1_efef03a72266a1e86728b0440cf42f87/佩佩手办_重绘.fbx";
    const string k_DefaultSavePath = "Assets/Resources/Pepe_Rigged.prefab";

    // ---------- 部件名关键字 → 骨骼名 匹配规则（按顺序优先） ----------
    static readonly string[][] k_Rules =
    {
        new[] { "头", "眼睛", "眼", "眉毛", "眉", "刘海", "兜帽", "蝴蝶结", "花饰", "尾巴", "脸" },
        new[] { "披风", "背饰" },
        new[] { "身体" },
        new[] { "文胸", "外套", "上衣", "胸口", "饰品" },
        new[] { "腰带" },
        new[] { "挎包", "挂带", "葫芦" },
        new[] { "裤子", "裤" },
        new[] { "绑腿", "腿环" },
        new[] { "脚环", "鞋子", "鞋" },
        new[] { "金属环", "挂坠" },
    };
    // 与规则同序的默认骨骼
    static readonly string[] k_RuleBones =
    {
        "DEF-spine.006",
        "DEF-spine.002",
        "DEF-spine",
        "DEF-spine.002",
        "DEF-spine.003",
        "DEF-spine.003",
        "DEF-pelvis.L",
        "DEF-thigh.L",
        "DEF-foot.L",
        "DEF-spine.002",
    };

    // ---------- 窗口字段 ----------
    GameObject m_f1Model;
    GameObject m_pepeModel;
    RuntimeAnimatorController m_animatorController;
    bool m_keepF1Mesh = false;
    string m_savePath = k_DefaultSavePath;

    // 部件名 → 骨骼名 映射（可手动编辑）
    List<PartBinding> m_bindings = new List<PartBinding>();

    // 骨骼名列表（供下拉框使用）
    string[] m_boneNames = new string[0];
    bool m_bonesLoaded = false;

    Vector2 m_scroll;

    [MenuItem("Tools/PePe/骨骼绑定工具")]
    static void Open()
    {
        var w = GetWindow<PepeBoneBinderWindow>("PePe 骨骼绑定工具");
        w.minSize = new Vector2(420, 520);
    }

    void OnEnable()
    {
        // 默认加载两个模型
        m_f1Model = AssetDatabase.LoadAssetAtPath<GameObject>(k_DefaultF1Path);
        m_pepeModel = AssetDatabase.LoadAssetAtPath<GameObject>(k_DefaultPepePath);
    }

    void OnGUI()
    {
        EditorGUILayout.Space();
        EditorGUILayout.LabelField("1. 选择模型（默认已指向项目资源）", EditorStyles.boldLabel);
        m_f1Model = (GameObject)EditorGUILayout.ObjectField("f_1 角色模型（含骨骼）", m_f1Model, typeof(GameObject), false);
        m_pepeModel = (GameObject)EditorGUILayout.ObjectField("佩佩手办模型（无骨骼）", m_pepeModel, typeof(GameObject), false);
        m_animatorController = (RuntimeAnimatorController)EditorGUILayout.ObjectField(
            "AnimatorController（可选）", m_animatorController, typeof(RuntimeAnimatorController), false);
        m_keepF1Mesh = EditorGUILayout.Toggle("保留 f_1 原始网格显示", m_keepF1Mesh);
        m_savePath = EditorGUILayout.TextField("生成 Prefab 路径", m_savePath);

        EditorGUILayout.Space();
        EditorGUILayout.LabelField("2. 部件 → 骨骼 映射", EditorStyles.boldLabel);

        GUILayout.BeginHorizontal();
        if (GUILayout.Button("自动匹配", GUILayout.Width(100)))
        {
            AutoMatch();
        }
        if (GUILayout.Button("刷新骨骼列表", GUILayout.Width(110)))
        {
            m_bonesLoaded = false;
        }
        GUILayout.EndHorizontal();

        if (!m_bonesLoaded && m_f1Model != null)
        {
            LoadBoneNames();
        }

        // 映射表
        m_scroll = EditorGUILayout.BeginScrollView(m_scroll, GUILayout.Height(220));
        if (m_bindings.Count == 0)
        {
            EditorGUILayout.HelpBox("点击「自动匹配」为每个部件指定骨骼", MessageType.Info);
        }
        for (int i = 0; i < m_bindings.Count; i++)
        {
            var b = m_bindings[i];
            EditorGUILayout.BeginHorizontal();
            EditorGUILayout.LabelField(b.partName, GUILayout.Width(130));
            if (m_boneNames.Length > 0)
            {
                int idx = System.Array.IndexOf(m_boneNames, b.boneName);
                if (idx < 0) idx = 0;
                b.boneName = m_boneNames[EditorGUILayout.Popup(idx, m_boneNames)];
            }
            else
            {
                b.boneName = EditorGUILayout.TextField(b.boneName);
            }
            if (GUILayout.Button("×", GUILayout.Width(22)))
            {
                m_bindings.RemoveAt(i);
                i--;
            }
            EditorGUILayout.EndHorizontal();
        }
        EditorGUILayout.EndScrollView();

        EditorGUILayout.Space();
        EditorGUILayout.LabelField("3. 生成", EditorStyles.boldLabel);
        EditorGUILayout.HelpBox(
            "生成结果：f_1 骨骼树 + Animator(Avatar=f_1) + 佩佩部件 SkinnedMeshRenderer。\n" +
            "运行时可 Resources.Load(\"Pepe_Rigged\") 实例化。",
            MessageType.Info);

        if (GUILayout.Button("生成绑定 Prefab", GUILayout.Height(36)))
        {
            BuildRiggedPrefab();
        }
    }

    /// <summary>
    /// 实例化 f_1 模型，收集骨骼名列表（DEF- 开头 + root），用完即销毁
    /// </summary>
    void LoadBoneNames()
    {
        m_bonesLoaded = true;
        var inst = CreateTempInstance(m_f1Model);
        if (inst == null) return;

        var names = new List<string>();
        foreach (var t in inst.GetComponentsInChildren<Transform>(true))
        {
            if (t.name.StartsWith("DEF-") || t.name == "root")
            {
                names.Add(t.name);
            }
        }
        m_boneNames = names.ToArray();
        DestroyImmediate(inst);
    }

    /// <summary>
    /// 自动匹配：关键字规则优先，未命中则按「归一化后的最近距离」兜底
    /// </summary>
    void AutoMatch()
    {
        if (m_f1Model == null || m_pepeModel == null)
        {
            EditorUtility.DisplayDialog("提示", "请先选择 f_1 模型和佩佩手办模型", "确定");
            return;
        }

        var f1 = CreateTempInstance(m_f1Model);
        var pepe = CreateTempInstance(m_pepeModel);
        if (f1 == null || pepe == null)
        {
            if (f1 != null) DestroyImmediate(f1);
            if (pepe != null) DestroyImmediate(pepe);
            return;
        }

        // 收集骨骼
        var bones = new List<Transform>();
        foreach (var t in f1.GetComponentsInChildren<Transform>(true))
        {
            if (t.name.StartsWith("DEF-") || t.name == "root")
            {
                bones.Add(t);
            }
        }

        // 计算两模型合并 Bounds，用于距离归一化（消除体型/单位差异）
        Bounds fb = GetCombinedBounds(f1);
        Bounds pb = GetCombinedBounds(pepe);
        float ratio = fb.size.y > 0.01f && pb.size.y > 0.01f ? fb.size.y / pb.size.y : 1f;

        // 收集佩佩部件
        var parts = new List<(string name, Transform t)>();
        foreach (var mf in pepe.GetComponentsInChildren<MeshFilter>(true))
        {
            if (mf.sharedMesh == null) continue;
            parts.Add((mf.gameObject.name, mf.transform));
        }

        m_bindings.Clear();
        foreach (var (name, t) in parts)
        {
            // 1) 关键字规则
            string boneName = MatchByRule(name);
            if (string.IsNullOrEmpty(boneName))
            {
                // 2) 距离兜底（归一化到 f_1 尺度）
                var pos = (t.position - pb.center) * ratio + fb.center;
                boneName = bones.OrderBy(b => Vector3.Distance(b.position, pos)).First().name;
            }
            m_bindings.Add(new PartBinding { partName = name, boneName = boneName });
        }

        DestroyImmediate(f1);
        DestroyImmediate(pepe);
        m_bonesLoaded = false; // 触发骨骼列表刷新
    }

    /// <summary>
    /// 关键字规则匹配（左右对称：部件名含 R 则选 .R 骨骼）
    /// </summary>
    string MatchByRule(string partName)
    {
        for (int i = 0; i < k_Rules.Length; i++)
        {
            if (k_Rules[i].Any(k => partName.Contains(k)))
            {
                string bone = k_RuleBones[i];
                if (partName.Contains("R") || partName.Contains("右"))
                {
                    bone = bone.Replace(".L", ".R");
                }
                return bone;
            }
        }
        return null;
    }

    /// <summary>
    /// 执行绑定：生成 Pepe_Rigged 根对象并保存为 Prefab
    /// </summary>
    void BuildRiggedPrefab()
    {
        if (m_f1Model == null || m_pepeModel == null)
        {
            EditorUtility.DisplayDialog("提示", "请先选择 f_1 模型和佩佩手办模型", "确定");
            return;
        }
        if (m_bindings.Count == 0)
        {
            EditorUtility.DisplayDialog("提示", "请先点击「自动匹配」生成部件映射", "确定");
            return;
        }

        // 临时对象统一用 hideFlags 标记，不污染场景；根对象保留展示
        var f1 = (GameObject)Object.Instantiate(m_f1Model);
        var pepe = (GameObject)Object.Instantiate(m_pepeModel);
        f1.name = "f1_Skeleton";
        pepe.name = "Pepe_Parts";

        // 解开 prefab 连接，方便重排父子关系（非 prefab 实例则跳过）
        if (PrefabUtility.IsPartOfAnyPrefab(f1))
        {
            PrefabUtility.UnpackPrefabInstance(f1, PrefabUnpackMode.Completely, InteractionMode.UserAction);
        }
        if (PrefabUtility.IsPartOfAnyPrefab(pepe))
        {
            PrefabUtility.UnpackPrefabInstance(pepe, PrefabUnpackMode.Completely, InteractionMode.UserAction);
        }

        // 1) 收集骨骼
        var bones = new Dictionary<string, Transform>();
        foreach (var t in f1.GetComponentsInChildren<Transform>(true))
        {
            if (t.name.StartsWith("DEF-") || t.name == "root")
            {
                bones[t.name] = t;
            }
        }
        if (bones.Count == 0)
        {
            Debug.LogError("未在 f_1 中找到 DEF- 骨骼，请确认模型已按 Humanoid 导入");
            Object.DestroyImmediate(f1);
            Object.DestroyImmediate(pepe);
            return;
        }

        // 2) 移除 f_1 的网格（默认），只保留骨骼树
        if (!m_keepF1Mesh)
        {
            foreach (var r in f1.GetComponentsInChildren<Renderer>(true))
            {
                Object.DestroyImmediate(r);
            }
            foreach (var mf in f1.GetComponentsInChildren<MeshFilter>(true))
            {
                Object.DestroyImmediate(mf);
            }
        }

        // 3) 绑定每个部件
        int bound = 0;
        foreach (var b in m_bindings)
        {
            var part = pepe.transform.Find(b.partName);
            if (part == null)
            {
                // 部件可能嵌套，递归查找
                part = FindChildRecursive(pepe.transform, b.partName);
            }
            if (part == null)
            {
                Debug.LogWarning("找不到部件: " + b.partName);
                continue;
            }

            Transform bone = null;
            if (!bones.TryGetValue(b.boneName, out bone))
            {
                // 骨骼名对不上时按距离兜底
                bone = bones.Values.OrderBy(x => Vector3.Distance(x.position, part.position)).First();
                Debug.LogWarning("骨骼 " + b.boneName + " 不存在，部件 " + b.partName + " 改用 " + bone.name);
            }

            BindPart(part, bone);
            bound++;
        }

        // 4) 组织根对象：Pepe_Rigged（先清理旧的同名结果）
        var old = GameObject.Find("Pepe_Rigged");
        if (old != null) Object.DestroyImmediate(old);
        var root = new GameObject("Pepe_Rigged");
        f1.transform.SetParent(root.transform, true);
        pepe.transform.SetParent(root.transform, true);

        // 5) Animator：Avatar 直接用 f_1 的 Humanoid Avatar
        var animator = f1.GetComponent<Animator>();
        if (animator == null) animator = f1.AddComponent<Animator>();
        var avatar = AssetDatabase.LoadAssetAtPath<Avatar>(AssetDatabase.GetAssetPath(m_f1Model));
        if (avatar != null)
        {
            animator.avatar = avatar;
            animator.applyRootMotion = true;
        }
        else
        {
            Debug.LogError("未能加载 f_1 的 Avatar，请确认 f_1.fbx 已按 Humanoid 导入");
        }
        if (m_animatorController != null)
        {
            animator.runtimeAnimatorController = m_animatorController;
        }

        // 6) 保存 Prefab（输出目录不存在则创建）
        string dir = System.IO.Path.GetDirectoryName(m_savePath);
        if (!AssetDatabase.IsValidFolder(dir))
        {
            string[] parts = dir.Split('/');
            string cur = parts[0];
            for (int i = 1; i < parts.Length; i++)
            {
                if (!AssetDatabase.IsValidFolder(cur + "/" + parts[i]))
                {
                    AssetDatabase.CreateFolder(cur, parts[i]);
                }
                cur += "/" + parts[i];
            }
        }
        var saved = PrefabUtility.SaveAsPrefabAsset(root, m_savePath);
        if (saved != null)
        {
            Debug.Log("PePe 骨骼绑定完成：" + m_savePath + "（已绑定 " + bound + " 个部件）");
            EditorGUIUtility.PingObject(saved);
        }
        else
        {
            Debug.LogError("保存 Prefab 失败: " + m_savePath);
            Object.DestroyImmediate(root);
            return;
        }

        // 根对象保留在场景供预览，用户可手动删除
        Selection.activeGameObject = root;
    }

    /// <summary>
    /// 把一个静态部件转换为 SkinnedMeshRenderer，刚性绑定到指定骨骼
    /// </summary>
    static void BindPart(Transform part, Transform bone)
    {
        var mf = part.GetComponent<MeshFilter>();
        var mr = part.GetComponent<MeshRenderer>();
        if (mf == null || mf.sharedMesh == null) return;

        Mesh mesh = mf.sharedMesh;

        // 记录绑定时刻的世界矩阵
        Matrix4x4 partMatrix = part.localToWorldMatrix;
        Matrix4x4 boneMatrix = bone.localToWorldMatrix;

        // 挂到骨骼下并保持世界位姿（bindPose 会补偿顶点，静止时视觉不变）
        part.SetParent(bone, true);

        // 网格顶点数可能超过 BoneWeight 上限保护
        var boneWeights = new BoneWeight[mesh.vertexCount];
        for (int i = 0; i < boneWeights.Length; i++)
        {
            boneWeights[i].weight0 = 1f; // 全部顶点 100% 绑定该骨骼
        }

        // 转换组件
        var smr = part.gameObject.AddComponent<SkinnedMeshRenderer>();
        smr.sharedMesh = mesh;
        if (mr != null)
        {
            smr.sharedMaterials = mr.sharedMaterials;
        }
        smr.rootBone = bone;
        smr.bones = new[] { bone };
        smr.boneWeights = boneWeights;
        // bindPose = M_bone⁻¹ * M_part，绑定姿势下顶点落在原世界位置
        smr.bindposes = new[] { boneMatrix.inverse * partMatrix };

        // 移除静态网格组件
        Object.DestroyImmediate(mf);
        if (mr != null) Object.DestroyImmediate(mr);
    }

    /// <summary>
    /// 递归查找子物体
    /// </summary>
    static Transform FindChildRecursive(Transform root, string name)
    {
        for (int i = 0; i < root.childCount; i++)
        {
            var c = root.GetChild(i);
            if (c.name == name) return c;
            var r = FindChildRecursive(c, name);
            if (r != null) return r;
        }
        return null;
    }

    /// <summary>
    /// 合并所有 Renderer 的包围盒（含未启用物体）
    /// </summary>
    static Bounds GetCombinedBounds(GameObject go)
    {
        var renderers = go.GetComponentsInChildren<Renderer>(true);
        if (renderers.Length == 0) return new Bounds(go.transform.position, Vector3.one);
        var b = renderers[0].bounds;
        for (int i = 1; i < renderers.Length; i++)
        {
            b.Encapsulate(renderers[i].bounds);
        }
        return b;
    }

    /// <summary>
    /// 创建临时实例（隐藏、不保存、用于计算）
    /// </summary>
    static GameObject CreateTempInstance(GameObject source)
    {
        if (source == null) return null;
        var inst = (GameObject)Object.Instantiate(source);
        inst.hideFlags = HideFlags.HideAndDontSave;
        return inst;
    }

    /// <summary>
    /// 部件 → 骨骼 绑定记录
    /// </summary>
    [System.Serializable]
    class PartBinding
    {
        public string partName;
        public string boneName;
    }
}
