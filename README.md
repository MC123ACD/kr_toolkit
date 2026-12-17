# KRToolkit

一个基于 Python 的工具集，用于处理《Kingdom Rush》游戏数据与图像资源。

支持反编译 LuaJIT 字节码、转换 Cocos2d-x 关卡/动画数据、生成与拆分图集、编辑波次数据等。

---

## 功能

### 1. 数据处理
1. **反编译器**：用于反编译 LuaJIT 的字节码文件。
2. **关卡转换器**：用于将 Cocos2d-x 的 XML 关卡数据转换为 Lua 格式。
3. **动画转换器**：用于将 Cocos2d-x 的 XML 动画数据转换为 Lua 格式。
4. **波次编辑器**：用于通过 GUI 编辑波次数据。
5. **表格排序器**：用于排序 Lua 表格数据。

### 2. 图像处理
1. **图集生成器**：用于生成图集与相应数据文件。
2. **图集拆分器**：用于拆分图集为多个单独的图片文件。
3. **图像处理器**：用于处理多个图像文件，对其进行统一的处理操作，如缩放、锐化、变暗等。

### 3. 辅助工具
1. **锚点测量器**：用于测量图像中的锚点位置。
2. **重命名器**：用于拖拽命名图片，批量重命名为蛇形命名法。

---

## 依赖

### 1. 工具

| 名称 | 用途 | 链接 |
| --- | --- | --- |
| ASTC Encoder | 压缩 ASTC 格式的图像 | https://github.com/ARM-software/astc-encoder |
| LuaJIT Decompiler | 反编译 LuaJIT 的二进制文件 | https://github.com/marsinator358/luajit-decompiler-v2 |
| Texconv | 压缩 BC 格式的图像 | https://github.com/microsoft/DirectXTex |

### 2. 库

| 名称 | 用途 | 链接 |
| --- | --- | --- |
| Jinja2 | 模板渲染 | https://pypi.org/project/jinja2/ |
| Luadata | Lua 数据处理 | https://pypi.org/project/luadata/ |
| Pillow | 图像处理 | https://pypi.org/project/pillow/ |
| Pydantic | 数据类的定义与验证 | https://pypi.org/project/pydantic/ |
| PyYAML | YAML 解析与生成 | https://pypi.org/project/pyyaml/ |
| PySide6 | GUI 应用 | https://pypi.org/project/pyside6/ |
| PythonI18N | 国际化 | https://pypi.org/project/python-i18n/ |
| QtPydantic | 将 PySide6 中的 Point、Size、Rect 等类转换为 Pydantic 数据类 | https://pypi.org/project/qt-pydantic/ |
| Rectpack | 图集打包 | https://pypi.org/project/rectpack/ |

### 3. 其他

| 名称 | 用途 | 链接 |
| --- | --- | --- |
| Lucide | GUI 的图标库 | https://lucide.nodejs.cn/ |