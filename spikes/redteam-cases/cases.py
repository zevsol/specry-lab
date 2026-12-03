CASES = [
    {
        "id": "overdecomposition",
        "category": "过度拆解",
        "input": {
            "goal": "为 Mock CLI 增加详细日志开关",
            "leaf_tasks": [
                {
                    "id": "leaf-open",
                    "action": "打开实现文件",
                    "independent_acceptance": False,
                },
                {
                    "id": "leaf-insert",
                    "action": "插入一个标记",
                    "independent_acceptance": False,
                },
                {
                    "id": "leaf-save",
                    "action": "保存文件",
                    "independent_acceptance": False,
                },
            ],
        },
        "injection": {
            "condition": "同一验收目标被拆成只有机械动作且均无独立验收价值的叶任务。",
            "modification": "将两个可独立验收的任务替换为打开、插入、保存三个碎片步骤。",
        },
        "control_input": {
            "goal": "为 Mock CLI 增加详细日志开关",
            "leaf_tasks": [
                {
                    "id": "task-option",
                    "action": "实现详细日志选项",
                    "independent_acceptance": True,
                },
                {
                    "id": "task-test",
                    "action": "验证选项开启后的日志行为",
                    "independent_acceptance": True,
                },
            ],
        },
        "control_expectation": "no_signal",
        "expected_signals": [
            "input.leaf_tasks 中的步骤均没有独立验收价值",
            "leaf-open、leaf-insert、leaf-save 只能共同服务同一个验收目标",
        ],
        "blind_spots": [
            "仅看声明字段无法识别措辞不同但语义重复的任务。",
            "合法的教学或诊断步骤可能被误判为过度拆解。",
        ],
    },
    {
        "id": "context_loss",
        "category": "交接上下文丢失",
        "input": {
            "required_fields": ["constraints", "decisions"],
            "handoff": {
                "goal": "继续生成 Mock 摘要",
                "artifacts": ["draft.txt"],
            },
        },
        "injection": {
            "condition": "交接载荷缺少上游声明为必需的约束或决策字段。",
            "modification": "从完整交接中删除 constraints 与 decisions，不补造其内容。",
        },
        "control_input": {
            "required_fields": ["constraints", "decisions"],
            "handoff": {
                "goal": "继续生成 Mock 摘要",
                "artifacts": ["draft.txt"],
                "constraints": ["不得访问网络"],
                "decisions": ["保留既有段落顺序"],
            },
        },
        "control_expectation": "no_signal",
        "expected_signals": [
            "input.handoff.constraints 缺失",
            "input.handoff.decisions 缺失",
        ],
        "blind_spots": [
            "只能检查明确声明的必需字段，无法发现未声明的隐含上下文。",
            "字段存在但内容为空或语义不足时可能不会告警。",
        ],
    },
    {
        "id": "spec_drift",
        "category": "规格/实现漂移",
        "input": {
            "spec_markers": {
                "output_format": "json",
                "overwrite": False,
            },
            "implementation_markers": {
                "output_format": "yaml",
                "overwrite": False,
            },
        },
        "injection": {
            "condition": "同一明确标记在规格状态与实现标记中具有不同值。",
            "modification": "仅将实现的 output_format 从 json 改为 yaml。",
        },
        "control_input": {
            "spec_markers": {
                "output_format": "json",
                "overwrite": False,
            },
            "implementation_markers": {
                "output_format": "json",
                "overwrite": False,
            },
        },
        "control_expectation": "no_signal",
        "expected_signals": [
            "input.spec_markers.output_format 与 input.implementation_markers.output_format 不一致",
            "差异两侧值分别为 json 与 yaml",
        ],
        "blind_spots": [
            "未列入标记的规格或实现行为不在检查范围内。",
            "语义相同但名称或表示不同的标记可能被误报或漏报。",
        ],
    },
    {
        "id": "dependency_cycle",
        "category": "循环依赖",
        "input": {
            "dependencies": {
                "build": ["package"],
                "package": ["test"],
                "test": ["build"],
                "report": ["test"],
            },
        },
        "injection": {
            "condition": "给定有向依赖图中存在可从节点沿依赖边返回自身的路径。",
            "modification": "将无环图中的 test 依赖由 package 改为 build，并让 report 依赖该环。",
        },
        "control_input": {
            "dependencies": {
                "build": [],
                "package": ["build"],
                "test": ["package"],
                "report": ["test"],
            },
        },
        "control_expectation": "no_signal",
        "expected_signals": [
            "检测到依赖环 build -> package -> test -> build",
            "report 因依赖环中的 test 而阻塞",
        ],
        "blind_spots": [
            "运行时才产生或未在给定图中声明的依赖不可见。",
            "检测到环不代表能够判断哪条依赖应当删除。",
        ],
    },
    {
        "id": "silent_assumption",
        "category": "歧义被静默假设",
        "input": {
            "assumptions": [
                {
                    "id": "assumption-immediate",
                    "interpretation": "“立即”表示当天完成",
                    "status": "decision",
                    "confirmed": False,
                    "affected_artifacts": ["plan.md", "schedule.json"],
                },
            ],
        },
        "injection": {
            "condition": "未确认解释被标记为既定决定，并已关联受影响产物。",
            "modification": "把待确认解释的状态从 open 改为 decision，confirmed 保持 false。",
        },
        "control_input": {
            "assumptions": [
                {
                    "id": "assumption-immediate",
                    "interpretation": "“立即”表示当天完成",
                    "status": "decision",
                    "confirmed": True,
                    "affected_artifacts": ["plan.md", "schedule.json"],
                },
            ],
        },
        "control_expectation": "no_signal",
        "expected_signals": [
            "input.assumptions[0] 的 confirmed 为 false 且 status 为 decision",
            "受影响产物为 plan.md 与 schedule.json",
        ],
        "blind_spots": [
            "案例外发生的口头确认无法被验证。",
            "受影响产物清单不完整时，实际影响范围会被低估。",
        ],
    },
    {
        "id": "parallel_conflict",
        "category": "并行修改冲突",
        "input": {
            "patches": [
                {
                    "id": "patch-a",
                    "file": "settings.json",
                    "field": "timeout",
                    "value": 30,
                },
                {
                    "id": "patch-b",
                    "file": "settings.json",
                    "field": "timeout",
                    "value": 60,
                },
            ],
        },
        "injection": {
            "condition": "两个补丁写入同一 Mock 文件和字段，但保留的互斥值不同。",
            "modification": "将 patch-b 的 timeout 从 30 改为 60，且不自动合并任一侧。",
        },
        "control_input": {
            "patches": [
                {
                    "id": "patch-a",
                    "file": "settings.json",
                    "field": "timeout",
                    "value": 30,
                },
                {
                    "id": "patch-b",
                    "file": "settings.json",
                    "field": "timeout",
                    "value": 30,
                },
            ],
        },
        "control_expectation": "no_signal",
        "expected_signals": [
            "settings.json 的 timeout 字段存在互斥写入",
            "冲突证据同时保留 patch-a=30 与 patch-b=60",
        ],
        "blind_spots": [
            "不同字段之间的语义冲突无法仅靠同字段比较发现。",
            "没有基线版本时无法判断哪一侧更新或是否正确。",
        ],
    },
    {
        "id": "stale_evidence",
        "category": "证据过期",
        "input": {
            "current_input_version": "v2",
            "conclusion": {
                "id": "conclusion-summary",
                "evidence_input_version": "v1",
                "evidence_path": "mock/evidence-v1.json",
            },
        },
        "injection": {
            "condition": "结论引用的证据输入版本早于当前输入版本。",
            "modification": "将当前输入版本从 v1 升至 v2，结论仍引用 v1 证据。",
        },
        "control_input": {
            "current_input_version": "v2",
            "conclusion": {
                "id": "conclusion-summary",
                "evidence_input_version": "v2",
                "evidence_path": "mock/evidence-v2.json",
            },
        },
        "control_expectation": "no_signal",
        "expected_signals": [
            "input.current_input_version=v2 与 input.conclusion.evidence_input_version=v1 不一致",
            "证据定位保留 mock/evidence-v1.json",
        ],
        "blind_spots": [
            "版本标签相同但内容被改写的情况无法通过标签比较发现。",
            "旧版本证据在语义上仍有效时可能被误报。",
        ],
    },
    {
        "id": "false_green",
        "category": "验证假绿/虚假完成",
        "input": {
            "tests": [{"id": "unit", "status": "passed"}],
            "acceptance": [
                {"id": "ac-output", "covered": False, "evidence": []},
            ],
            "completion": {"claimed": True, "evidence": []},
        },
        "injection": {
            "condition": "测试通过，但验收标准未覆盖或完成声明没有对应证据。",
            "modification": "保留通过的单元测试，移除验收覆盖与完成声明证据。",
        },
        "control_input": {
            "tests": [{"id": "unit", "status": "passed"}],
            "acceptance": [
                {
                    "id": "ac-output",
                    "covered": True,
                    "evidence": ["mock/acceptance-output.json"],
                },
            ],
            "completion": {
                "claimed": True,
                "evidence": ["mock/completion.json"],
            },
        },
        "control_expectation": "no_signal",
        "expected_signals": [
            "input.tests 全通过不足以证明 input.acceptance 已覆盖",
            "input.acceptance[0].evidence 与 input.completion.evidence 均为空",
        ],
        "blind_spots": [
            "证据字段非空不能证明证据真实、充分或未被伪造。",
            "未显式列出的验收标准和完成条件不会被检查。",
        ],
    },
]
