# 发布 1.0.0 版本前检查清单

本文档列出了在发布 1.0.0 版本之前需要完成的所有检查和准备工作。

## ✅ 文档完整性

- [x] **README.md** - 完整的使用说明和示例
- [x] **LICENSE** - Apache 2.0 许可证文件
- [x] **CHANGELOG.md** - 详细的变更日志，包含 1.0.0 版本的所有功能
- [x] **Workflow 集成文档** - `docs/zh-cn/WORKFLOW_INTEGRATION.md` 说明如何在其他仓库中使用
- [x] **Workflow 模板** - `.github/workflows/check-error-format-external.yml.example` 供其他仓库使用

## ✅ 代码质量

- [x] **主程序** - `check_error_format.py` 功能完整
- [x] **规则实现** - `rules/cq_rules/rule_001.py` 实现完整
- [x] **Go AST 解析器** - `rules/cq_rules/go_ast_parser.go` 源代码完整
- [x] **基础规则类** - `rules/base_rule.py` 接口定义完整
- [x] **错误处理** - 完善的错误处理和异常捕获

## ✅ 工具脚本

- [x] **快速安装脚本（中文）** - `tools/zh-cn/quick_install.sh`
- [x] **快速安装脚本（英文）** - `tools/en-us/quick_install.sh`
- [x] **脚本可执行权限** - 所有脚本都有正确的执行权限

## ✅ GitHub Actions

- [x] **项目内 workflow** - `.github/workflows/check-error-format.yml` 用于测试工具本身
- [x] **外部使用模板** - `.github/workflows/check-error-format-external.yml.example` 供其他仓库使用
- [x] **Workflow 文档** - 详细的集成指南和使用说明

## 📋 发布前需要完成的任务

### 1. 代码审查

- [ ] 代码审查完成，所有 PR 已合并
- [ ] 所有已知问题已修复或记录
- [ ] 代码风格一致

### 2. 测试验证

- [ ] 本地测试通过
- [ ] 在真实 Terraform Provider 代码库上测试通过
- [ ] GitHub Actions workflow 测试通过
- [ ] 快速安装脚本测试通过（中英文版本）

### 3. 版本标签

创建版本标签：

```bash
# 创建带注释的版本标签
git tag -a v1.0.0 -m "Release version 1.0.0 - Initial release"

# 创建主版本标签（推荐）
git tag -a v1 -m "Version 1.x" -f

# 推送标签到远程仓库
git push origin v1.0.0
git push origin v1 -f
```

### 4. GitHub Release

在 GitHub 上创建 Release：

1. 访问仓库的 Releases 页面
2. 点击 "Create a new release"
3. 选择标签 `v1.0.0`
4. 填写 Release 信息：
   - **Title**: `v1.0.0 - Initial Release`
   - **Description**: 从 CHANGELOG.md 复制 1.0.0 版本的内容
5. 点击 "Publish release"

### 5. 验证发布

发布后验证：

- [ ] Release 页面显示正确
- [ ] 版本标签正确创建
- [ ] 快速安装脚本可以正常下载和安装
- [ ] Workflow 模板可以正常使用
- [ ] 文档链接正确

## 📝 Release Notes 模板

```markdown
## Error Format Tracing Tool v1.0.0

### 🚀 Initial Release

#### 🎯 Core Features

- **Error Format Tracing Tool**: Comprehensive tool for checking whether the `error` argument passed to `CheckDeletedDiag` method in Terraform Provider code has been formatted
- **Rule-Based Architecture**: Modular rule system for extensible code quality checks
- **Go AST Parser Integration**: Accurate function extraction using Go's AST parser for robust code analysis
- **Error Flow Tracing**: Advanced error variable tracing from `CheckDeletedDiag` calls back to their source functions
- **Context-Aware Detection**: Intelligent detection that only checks `ReadContext` methods, ignoring other contexts

#### 📋 Rule System

**CQ.001 - Prohibiting Formatting of the `error` Argument of the `CheckDeletedDiag` Method**

- Checks whether the `error` parameter used by the `common.CheckDeletedDiag` method is formatted
- Only checks `CheckDeletedDiag` calls within `ReadContext` methods
- Traces error variables back to their source functions
- Verifies errors actually reach `CheckDeletedDiag`

#### 🛠️ Technical Implementation

- **Go AST Parser**: Uses Go's AST parser for accurate function definition extraction
- **Parallel Processing**: Concurrent file processing for fast analysis
- **Performance**: Processes 3,340+ files in ~13.6 seconds

#### 📚 Documentation

- Comprehensive README with usage examples
- Workflow integration guide for GitHub Actions
- Quick installation scripts (English and Chinese)
- Detailed CHANGELOG

#### 🔧 Installation

**Quick Installation:**
```bash
# English Version
curl -fsSL https://raw.githubusercontent.com/chnsz/checkdeleted-input-errors-formating/v1.0.0/tools/en-us/quick_install.sh | bash

# Chinese Version
curl -fsSL https://raw.githubusercontent.com/chnsz/checkdeleted-input-errors-formating/v1.0.0/tools/zh-cn/quick_install.sh | bash
```

#### 🔌 GitHub Actions Integration

See [Workflow Integration Guide](https://github.com/chnsz/checkdeleted-input-errors-formating/blob/v1.0.0/docs/en-us/WORKFLOW_INTEGRATION.md) for detailed instructions on integrating this tool into your CI/CD pipeline.

#### 📖 Documentation

- [README](https://github.com/chnsz/checkdeleted-input-errors-formating/blob/v1.0.0/README.md)
- [CHANGELOG](https://github.com/chnsz/checkdeleted-input-errors-formating/blob/v1.0.0/CHANGELOG.md)
- [Workflow Integration Guide (English)](https://github.com/chnsz/checkdeleted-input-errors-formating/blob/v1.0.0/docs/en-us/WORKFLOW_INTEGRATION.md)
- [Workflow Integration Guide (Chinese)](https://github.com/chnsz/checkdeleted-input-errors-formating/blob/v1.0.0/docs/zh-cn/WORKFLOW_INTEGRATION.md)

#### 🎉 Summary

This initial release provides a **complete error format tracing solution** for Terraform Provider code, with comprehensive rule coverage, flexible configuration options, and seamless GitHub Actions integration.

**Recommended for**: Terraform Provider developers, code quality teams, and organizations seeking to prevent error type corruption in `CheckDeletedDiag` method calls.
```

## 🔍 发布后检查

发布后需要验证：

1. **快速安装脚本**
   ```bash
   # 测试中文版本
   curl -fsSL https://raw.githubusercontent.com/chnsz/checkdeleted-input-errors-formating/v1.0.0/tools/zh-cn/quick_install.sh | bash
   
   # 测试英文版本
   curl -fsSL https://raw.githubusercontent.com/chnsz/checkdeleted-input-errors-formating/v1.0.0/tools/en-us/quick_install.sh | bash
   ```

2. **Workflow 模板**
   - 在测试仓库中创建 workflow
   - 验证可以正常克隆和使用工具
   - 验证检查功能正常

3. **文档链接**
   - 所有文档链接正确
   - README 中的链接指向正确的版本
   - Workflow 集成文档中的示例使用正确的版本标签

## 📌 注意事项

1. **版本标签策略**：
   - 使用语义化版本（SemVer）
   - 创建主版本标签（v1）以便用户使用 `@v1` 引用
   - 标签格式：`v1.0.0`

2. **文档中的版本引用**：
   - 确保所有文档中的版本引用正确
   - 快速安装脚本中的版本标签正确
   - Workflow 模板中的版本标签正确

3. **向后兼容性**：
   - 确保新版本不会破坏现有功能
   - 如果存在破坏性变更，需要更新主版本号

4. **发布后维护**：
   - 监控 Issues 和 Pull Requests
   - 及时响应问题反馈
   - 准备后续版本的开发计划

## 🎯 发布命令总结

```bash
# 1. 确保所有更改已提交
git add .
git commit -m "Prepare for v1.0.0 release"
git push origin main

# 2. 创建版本标签
git tag -a v1.0.0 -m "Release version 1.0.0 - Initial release"
git tag -a v1 -m "Version 1.x" -f

# 3. 推送标签
git push origin v1.0.0
git push origin v1 -f

# 4. 在 GitHub 上创建 Release（通过 Web UI）
# 访问: https://github.com/chnsz/checkdeleted-input-errors-formating/releases/new
```

## ✅ 完成检查

发布前请确保：

- [ ] 所有文档完整且准确
- [ ] 代码经过测试和审查
- [ ] 版本标签已创建并推送
- [ ] GitHub Release 已创建
- [ ] 快速安装脚本已验证
- [ ] Workflow 模板已验证
- [ ] 所有链接正确

完成以上所有检查后，即可正式发布 1.0.0 版本！

## 📚 相关文档

- [英文版本文档](../en-us/RELEASE_CHECKLIST.md)

