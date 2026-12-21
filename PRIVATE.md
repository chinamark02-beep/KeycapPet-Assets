# KeycapPet 私人素材仓库

`keyboards` 保存键盘原始资料、设计、装配清单和分机位图集，`keycaps` 保存键帽素材与模型。相同内容在 Git 中复用一个文件对象，原有引用路径保留。源码库的 `library` 子模块固定到验收过的版本。在项目根目录执行 `git submodule update --init -- library` 即可还原。文档和建模脚本中的上级路径以此目录结构为准。

客户端只读标签 `keycappet` 的 Release。`catalog.json` 包含目录和缩略图，每套已发布搭配对应一个独立 ZIP。使用 `python tools/export_catalog.py --all --out artifacts/private-export` 在主项目生成，避免把原图、工程文件、个人授权和编辑器缓存放进运行时包。先核验 ZIP 和摘要，再发布目录。仅在私人范围内保管，分享前单独确认授权。

仅迁移来源仓库当前已跟踪的素材，保留原始许可。每项资料的来源见各套件文档。请勿公开该仓库。
