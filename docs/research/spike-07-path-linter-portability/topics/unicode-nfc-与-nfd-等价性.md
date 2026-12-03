# Unicode NFC 与 NFD 等价性：证据基线

本文只建立 Spike-07 任务 6.1 的可替换 Phase-0 研究基线。下文的输入/输出契约和验收结果是后续原型的**候选预期**，不是本主题既有独立实现的观察，也不是已批准的 Specry 架构、生产 API、仓库安全策略或真实文件系统行为。

## Evidence

### 仓库来源与直接观察

| 来源路径 | 可复核的仓库观察 | 对本主题的证据边界 |
| --- | --- | --- |
| `spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py:14-67` | 既有私有 `_canonicalize` 先做一次严格 UTF-8 percent decode，再拒绝单路径内混用 `/` 与 `\`，随后执行 `unicodedata.normalize("NFC", decoded)`，最后把反斜杠替换为 `/`。 | 可证明一个组合式成对实验使用了 NFC；它不是独立的 Unicode 规范化函数，也不能证明 percent decode、分隔符策略和 NFC 的组合顺序已成为长期契约。 |
| `spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py:84-108` | `compare_path_pair` 分别 canonicalize 左右输入；canonical 字符串逐字相同时返回 `equivalent / canonical_match`，否则返回 `reject / canonical_mismatch`。 | 这是纯词法成对关系；`equivalent` 不表示仓库允许、文件身份相同或无碰撞，`reject` 也不表示任一原始字符串单独无效。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-01-pairwise-boundaries.json:69-93`<br>`spikes/spike-07-path-linter-portability/tests/test_topic_01_pairwise_boundaries.py:16-49` | 固定合成对把 NFC `docs/café.txt` 与 NFD `docs/café.txt` 判为等价，两侧 canonical 均为 NFC；`①.txt` 与 `1.txt` 则保持不同并判为 `canonical_mismatch`。测试源码断言完整结果、重复调用一致性，并对等价对交换左右输入。 | 这些夹具和断言覆盖一个 Latin-1 组合字符及一个兼容性字符反例；不是本任务新运行的测试，也未覆盖完整 Unicode、真实文件系统或独立单路径函数。 |
| `spikes/spike-07-path-linter-portability/src/url_percent_escape_解码策略.py:28-69`<br>`spikes/spike-07-path-linter-portability/tests/test_url_percent_escape_解码策略.py:170-183` | 独立 URL percent escape 解码器只解码并返回字符串，没有调用 NFC；测试明确断言 percent 解码后的 `e\u0301` 仍为两个 code point，且不等于 `é`。 | 说明现有独立解码层保留 NFD，不能把成对比较器的 NFC 行为归给该解码器；各层是否组合仍未由本主题决定。 |
| `spikes/spike-07-path-linter-portability/tests/test_posix_dot_segment_归一化.py:129-136` | POSIX dot-segment 实验明确断言首段 `e\u0301` 保持两个 code point，归一化 dot segment 后仍保留该组合序列。 | 其他词法规范化不会隐式提供 NFC/NFD 等价；本主题需要自己的候选契约和测试。 |
| `spikes/unit-indexing/semantic_path.py:10-11,73-87`<br>`spikes/unit-indexing/tests/test_semantic_edges.py:58-88` | 另一独立 Spike 使用 NFKC 加 `casefold` 生成语义路径碰撞键；测试观察到全角 `Ｔｅａｍ/Ｓｅａｒｃｈ` 与 ASCII `team/search` 归入同一碰撞组。 | NFKC 与 casefold 会合并 NFC 不会合并的输入；该碰撞实验不能作为本主题采用兼容性归一化、大小写折叠或相同碰撞策略的依据。 |
| `docs/research/spike-05-integration-map/evidence-inventory.md:207-208,214-224` | OPEN-S202 记录 Unicode 规范化尚未冻结为规则，OPEN-X04 记录语义路径与 Spike-02 之间没有共同解析、转义、归一化或改名协议。 | 本基线不能宣称补齐跨 Spike 协议，也不能把任一实验的 NFC 或 NFKC 选择提升为已批准的集成决策。 |
| `openspec/changes/spike-07-path-linter-portability/specs/portable-semantic-path-validation/spec.md:9-52` | 当前 change 要求本地命名合成夹具、稳定且可定位的失败诊断、清晰证据边界、可运行本地测试和无外部副作用。 | 契约规定后续证据质量，不预先批准 NFC、等价判定、碰撞处理或任何具体诊断成为生产策略。 |

### 候选输入/输出契约（尚未实现）

本主题先隔离一个纯词法函数 `N(path)`，不修改既有成对比较器，不接入 percent decoder、mixed-separator 处理、dot-segment 归一化、仓库边界或碰撞检测，也不访问文件系统或网络。

**输入**

- `path` 是一个非空、可按 UTF-8 编码的 Python 字符串，且不含 NUL（`U+0000`）。长度单位是 Python `len(path)` 的 Unicode code point 数，不是 UTF-8 字节数。
- 输入可以包含 `/`、`\`、`%`、dot segment、已组合字符、分解组合序列及其他 Unicode 字符；本函数只把它们视为字符串内容，不验证路径语法。
- 非字符串、空串、NUL 和 unpaired surrogate 不属于本基线的有效输入域；其拒绝原因、诊断码和位置留给后续无效夹具与诊断任务，不能从 `N` 的成功输出反推这些输入已被接受。

**处理与输出**

1. 对完整输入调用语义等同于 `unicodedata.normalize("NFC", path)` 的规范化，返回 canonical NFC 字符串。
2. 只执行 canonical decomposition 与 canonical composition；不执行 NFKC/NFKD、大小写折叠、percent decoding、斜杠替换、dot-segment 消解、分段重组或仓库边界判断。
3. 两个有效输入的候选词法等价关系定义为 `left ≡NFC right`，当且仅当 `N(left) == N(right)`。该关系只比较 canonical 字符串，不产生 `allow`、文件身份或碰撞裁决。
4. 同一运行时的同一输入重复调用必须返回逐字相同的字符串，并满足幂等性 `N(N(path)) == N(path)`。
5. 输出不包含原始拼写、诊断或来源偏移；原始名称展示、碰撞成员定位及跨 Unicode 数据库版本的兼容性不属于这个最小函数的输出。

## Unknown

**U01：两个原始拼写不同但 NFC canonical 相同的路径同时出现在一个仓库时，应被视为同一逻辑路径的等价引用，还是必须由某一层报告重复/碰撞？**

既有 `compare_path_pair` 只比较两个输入并返回 `equivalent`，没有接收仓库条目集合或定义碰撞诊断；`spikes/unit-indexing/semantic_path.py:73-87` 虽会按归一化键分组，却使用不同的 NFKC 加 casefold 规则，不能直接复用其语义。`docs/research/spike-05-integration-map/evidence-inventory.md:207-208,223` 也明确记录 Unicode 规则与共同归一化协议尚未冻结。仓库证据尚未回答碰撞检测由 linter、索引层还是调用方负责，以及应保留哪个原始拼写、如何定位另一个成员、使用何种稳定诊断；真实文件系统是否把两个名称视为同一实体也未验证。本基线只定义词法 canonical 与等价关系，不替后续任务选择碰撞策略。

## Acceptance

以下全部是本地合成、可精确判定的**候选预期例**，不是已运行结果。表中的 `\uXXXX` 是代码点转写记号，不表示输入包含字面反斜杠和 `u`；后续夹具应使用对应 JSON 转义，测试应以相同 code point 序列构造字符串。对每例分别计算 `N(left)` 和 `N(right)`，再按 canonical 字符串是否逐字相等判定 `≡NFC`。

| 案例 ID | 输入 `left` | 输入 `right` | 预期 `N(left)` | 预期 `N(right)` | 候选关系与判定要点 |
| --- | --- | --- | --- | --- | --- |
| `latin-nfc-nfd-equivalent` | `docs/caf\u00E9.txt` | `docs/cafe\u0301.txt` | `docs/caf\u00E9.txt` | `docs/caf\u00E9.txt` | 等价；原始左右字符串不同，NFD 的 `e + U+0301` 合成为 `U+00E9`。 |
| `hangul-jamo-nfc-equivalent` | `docs/\uD55C.txt` | `docs/\u1112\u1161\u11AB.txt` | `docs/\uD55C.txt` | `docs/\uD55C.txt` | 等价；预组成韩文音节与对应分解 Jamo 序列得到相同 NFC，不仅测试 Latin-1 特例。 |
| `already-nfc-preserved` | `docs/\u00E9.txt` | `docs/\u00E9.txt` | `docs/\u00E9.txt` | `docs/\u00E9.txt` | 等价且逐字不变；验证已规范化输入不被额外改写。 |
| `compatibility-character-not-folded` | `docs/\u2460.txt` | `docs/1.txt` | `docs/\u2460.txt` | `docs/1.txt` | 不等价；NFC 不把 `①` 兼容性折叠为 `1`，不能误用 NFKC。 |
| `case-and-accents-remain-significant` | `docs/R\u00E9sum\u00E9.txt` | `docs/re\u0301sume\u0301.txt` | `docs/R\u00E9sum\u00E9.txt` | `docs/r\u00E9sum\u00E9.txt` | 不等价；右侧组合序列正常合成，但首字母大小写仍不同，不执行 casefold。 |
| `percent-and-separator-not-decoded` | `docs%2Fcafe\u0301.txt` | `docs/caf\u00E9.txt` | `docs%2Fcaf\u00E9.txt` | `docs/caf\u00E9.txt` | 不等价；两侧分别完成 NFC，但字面 `%2F` 保留且不会变成 `/`。 |

判定通过的条件是：六例的两个 canonical 输出和等价/不等价关系全部精确匹配；每例重复调用结果一致，且两个输出分别满足幂等性。`latin-nfc-nfd-equivalent` 与 `hangul-jamo-nfc-equivalent` 还必须先断言原始左右字符串不同，避免夹具退化成相同输入；任一差异均可定位到具体案例 ID、成员和输出字段。上述例子只使用固定合成字符串，不调用外部服务，也不依赖真实文件或目录。

## 限制

- 本任务只阅读仓库材料并建立候选契约；尚未创建或运行本主题的 Spike-07 原型、夹具或单元测试，因此没有新的实现观察或测试通过声明。
- 引用既有测试源码只证明仓库中存在相应断言，不表示本任务重跑了前序测试；既有组合式比较器的结果也不能替代本主题独立 `N` 的实现验证。
- 六个候选例是人工构造的小样本，只覆盖 Latin、Hangul、一个兼容性字符、大小写和 percent 字面量；不能代表完整 Unicode、真实项目路径分布、误报率或安全性。
- NFC canonical 相等只是本实验的词法关系，不证明 macOS、Windows、Linux 或任何真实文件系统把名称视为同一文件，也不证明仓库边界允许或路径存在、可访问。
- 本契约不处理 Unicode 版本差异、非 shortest form 的全部边界、unpaired surrogate、NUL、空串、长度上限、视觉混淆、大小写等价或跨平台碰撞；这些不能因未出现在有效例中而被视为已接受。
- 仅做全字符串 NFC 不生成原始偏移映射，也不决定 NFD 输入的诊断位置、原始名称保留或 U01 的碰撞责任。

## 未验证假设

- 假设以独立 `N(path)` 和 canonical 字符串相等定义最小词法等价关系，足以让任务 6.2 至 6.7 构造确定性原型；这是否适合长期 API 或调用方尚未验证。
- 假设选择 NFC 而非 NFD 作为输出形式便于与既有成对实验对照；这只是候选约定，不是跨平台默认策略或生产存储格式决策。
- 假设在本主题内明确排除 NFKC、casefold、percent decoding 和分隔符转换，有助于隔离 Unicode 等价；未来各层的组合顺序、诊断责任及位置映射仍未决定。
- 假设固定运行时和标准库 Unicode 数据足以重放上表稳定字符；尚未验证不同 Python/Unicode 数据库版本对更广输入是否始终一致。
- 假设词法等价与仓库碰撞可以分层研究；二者是否应组合、由谁保留原始拼写及如何报告冲突仍是 U01，而非既定 Specry 架构。
