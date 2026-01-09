# Pre-Release Checklist for v1.0.0

This document lists all checks and preparations needed before releasing version 1.0.0.

## ✅ Documentation Completeness

- [x] **README.md** - Complete usage instructions and examples
- [x] **LICENSE** - Apache 2.0 license file
- [x] **CHANGELOG.md** - Detailed changelog with all features for version 1.0.0
- [x] **Workflow Integration Documentation** - `docs/en-us/WORKFLOW_INTEGRATION.md` explains how to use in other repositories
- [x] **Workflow Template** - `.github/workflows/check-error-format-external.yml.example` for use in other repositories

## ✅ Code Quality

- [x] **Main Program** - `check_error_format.py` is feature-complete
- [x] **Rule Implementation** - `rules/cq_rules/rule_001.py` is complete
- [x] **Go AST Parser** - `rules/cq_rules/go_ast_parser.go` source code is complete
- [x] **Base Rule Class** - `rules/base_rule.py` interface definition is complete
- [x] **Error Handling** - Comprehensive error handling and exception catching

## ✅ Tool Scripts

- [x] **Quick Install Script (Chinese)** - `tools/zh-cn/quick_install.sh`
- [x] **Quick Install Script (English)** - `tools/en-us/quick_install.sh`
- [x] **Script Permissions** - All scripts have correct execute permissions

## ✅ GitHub Actions

- [x] **Internal Workflow** - `.github/workflows/check-error-format.yml` for testing the tool itself
- [x] **External Use Template** - `.github/workflows/check-error-format-external.yml.example` for use in other repositories
- [x] **Workflow Documentation** - Detailed integration guide and usage instructions

## 📋 Tasks to Complete Before Release

### 1. Code Review

- [ ] Code review completed, all PRs merged
- [ ] All known issues fixed or documented
- [ ] Code style is consistent

### 2. Testing and Validation

- [ ] Local tests pass
- [ ] Tests pass on real Terraform Provider codebase
- [ ] GitHub Actions workflow tests pass
- [ ] Quick install scripts tested (both English and Chinese versions)

### 3. Version Tags

Create version tags:

```bash
# Create annotated version tag
git tag -a v1.0.0 -m "Release version 1.0.0 - Initial release"

# Create major version tag (recommended)
git tag -a v1 -m "Version 1.x" -f

# Push tags to remote repository
git push origin v1.0.0
git push origin v1 -f
```

### 4. GitHub Release

Create Release on GitHub:

1. Visit the repository's Releases page
2. Click "Create a new release"
3. Select tag `v1.0.0`
4. Fill in Release information:
   - **Title**: `v1.0.0 - Initial Release`
   - **Description**: Copy content for version 1.0.0 from CHANGELOG.md
5. Click "Publish release"

### 5. Post-Release Verification

Verify after release:

- [ ] Release page displays correctly
- [ ] Version tags created correctly
- [ ] Quick install scripts can download and install normally
- [ ] Workflow templates can be used normally
- [ ] Documentation links are correct

## 📝 Release Notes Template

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

## 🔍 Post-Release Checks

Verify after release:

1. **Quick Install Scripts**
   ```bash
   # Test Chinese version
   curl -fsSL https://raw.githubusercontent.com/chnsz/checkdeleted-input-errors-formating/v1.0.0/tools/zh-cn/quick_install.sh | bash
   
   # Test English version
   curl -fsSL https://raw.githubusercontent.com/chnsz/checkdeleted-input-errors-formating/v1.0.0/tools/en-us/quick_install.sh | bash
   ```

2. **Workflow Templates**
   - Create workflow in test repository
   - Verify tool can be cloned and used normally
   - Verify check functionality works normally

3. **Documentation Links**
   - All documentation links are correct
   - Links in README point to correct version
   - Examples in Workflow integration documentation use correct version tags

## 📌 Notes

1. **Version Tag Strategy**:
   - Use semantic versioning (SemVer)
   - Create major version tag (v1) so users can reference with `@v1`
   - Tag format: `v1.0.0`

2. **Version References in Documentation**:
   - Ensure all version references in documentation are correct
   - Version tags in quick install scripts are correct
   - Version tags in workflow templates are correct

3. **Backward Compatibility**:
   - Ensure new versions don't break existing functionality
   - If breaking changes exist, update major version number

4. **Post-Release Maintenance**:
   - Monitor Issues and Pull Requests
   - Respond to feedback promptly
   - Prepare development plan for subsequent versions

## 🎯 Release Command Summary

```bash
# 1. Ensure all changes are committed
git add .
git commit -m "Prepare for v1.0.0 release"
git push origin main

# 2. Create version tags
git tag -a v1.0.0 -m "Release version 1.0.0 - Initial release"
git tag -a v1 -m "Version 1.x" -f

# 3. Push tags
git push origin v1.0.0
git push origin v1 -f

# 4. Create Release on GitHub (via Web UI)
# Visit: https://github.com/chnsz/checkdeleted-input-errors-formating/releases/new
```

## ✅ Completion Checklist

Before release, ensure:

- [ ] All documentation is complete and accurate
- [ ] Code has been tested and reviewed
- [ ] Version tags have been created and pushed
- [ ] GitHub Release has been created
- [ ] Quick install scripts have been verified
- [ ] Workflow templates have been verified
- [ ] All links are correct

After completing all checks above, you can officially release version 1.0.0!

## 📚 Related Documentation

- [Chinese Version](../zh-cn/RELEASE_CHECKLIST.md)

