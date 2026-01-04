"""
CQ.001: Prohibiting Formatting of the `error` Argument of the `CheckDeletedDiag` Method

This rule checks whether the `error` parameter used by the `CheckDeletedDiag` method in Terraform Provider code is formatted.
If the `error` parameter is formatted (e.g., using `fmt.Errorf`), it will corrupt the original error type,
causing the method to fail to effectively recognize the error content.
"""
import os
import re
from pathlib import Path
from typing import List, Optional, Set, Tuple

from rules.base_rule import BaseRule, Issue


class Rule001(BaseRule):
    """CQ.001 Rule: Prohibiting Formatting of the `error` Argument of the `CheckDeletedDiag` Method"""
    
    def __init__(self):
        super().__init__(
            rule_id="CQ.001",
            rule_name="Prohibiting Formatting of the `error` Argument of the `CheckDeletedDiag` Method",
            description=(
                "Check whether the `error` parameter used by the `CheckDeletedDiag` method is formatted. "
                "Formatting will corrupt the original error type, causing failure to effectively recognize the error content."
            )
        )
        # Store function definition locations and content
        self.function_definitions: dict = {}
        # Store checked functions to avoid duplicate checks
        self.checked_functions: Set[str] = set()
        # Store reported functions to avoid duplicate reports
        self.reported_functions: Set[str] = set()
    
    def find_go_files(self, root_dir: Path) -> List[Path]:
        """Find all Go files"""
        go_files = []
        for path in root_dir.rglob("*.go"):
            # Skip vendor directory and test files
            if "vendor" not in str(path) and not path.name.endswith("_test.go"):
                go_files.append(path)
        return go_files
    
    def extract_function_definitions(self, file_path: Path, content: str):
        """Extract all function definitions from a file"""
        # Match function definition: func FunctionName(...) (...)
        func_pattern = re.compile(
            r'^func\s+(\w+)\s*\([^)]*\)\s*(?:\([^)]*\))?',
            re.MULTILINE
        )
        
        for match in func_pattern.finditer(content):
            func_name = match.group(1)
            # Calculate line number where function is located
            line_num = content[:match.start()].count('\n') + 1
            
            # Extract function body
            func_start = match.start()
            func_end = self._find_function_end(content, func_start)
            func_body = content[func_start:func_end]
            
            self.function_definitions[f"{file_path}:{func_name}"] = {
                'name': func_name,
                'file': str(file_path),
                'line': line_num,
                'body': func_body,
                'full_content': content
            }
    
    def _find_function_end(self, content: str, start_pos: int) -> int:
        """Find the end position of function body"""
        pos = start_pos
        
        # Simplified method: find the first '{' after function signature, then find matching '}'
        brace_start = -1
        paren_count = 0
        in_string = False
        string_char = None
        
        # Start searching from function definition
        i = start_pos
        while i < len(content):
            char = content[i]
            
            # Handle string literals
            if not in_string and char in ('"', '`', '\''):
                in_string = True
                string_char = char
                i += 1
                continue
            elif in_string and char == string_char:
                # Check if it's escaped
                if char != '`' and i > 0 and content[i-1] == '\\':
                    i += 1
                    continue
                in_string = False
                string_char = None
                i += 1
                continue
            
            if in_string:
                i += 1
                continue
            
            # Handle parentheses
            if char == '(':
                paren_count += 1
            elif char == ')':
                paren_count -= 1
            elif char == '{' and paren_count == 0:
                # Found function body start
                brace_start = i
                break
            
            i += 1
        
        if brace_start == -1:
            return len(content)
        
        # Now find matching closing brace from function body start
        brace_count = 1
        pos = brace_start + 1
        
        while pos < len(content):
            char = content[pos]
            
            # Handle string literals
            if not in_string and char in ('"', '`', '\''):
                in_string = True
                string_char = char
                pos += 1
                continue
            elif in_string and char == string_char:
                if char != '`' and pos > 0 and content[pos-1] == '\\':
                    pos += 1
                    continue
                in_string = False
                string_char = None
                pos += 1
                continue
            
            if in_string:
                pos += 1
                continue
            
            if char == '{':
                brace_count += 1
            elif char == '}':
                brace_count -= 1
                if brace_count == 0:
                    return pos + 1
            
            pos += 1
        
        return len(content)
    
    def find_check_deleted_calls(self, file_path: Path, content: str) -> List[Tuple[int, str]]:
        """Find all CheckDeletedDiag calls"""
        calls = []
        
        # Match common.CheckDeletedDiag or CheckDeletedDiag calls
        pattern = re.compile(
            r'(?:common\.)?CheckDeletedDiag\s*\(\s*\w+\s*,\s*(\w+)\s*,',
            re.MULTILINE
        )
        
        for match in pattern.finditer(content):
            error_var = match.group(1)
            line_num = content[:match.start()].count('\n') + 1
            calls.append((line_num, error_var))
        
        return calls
    
    def trace_error_source(self, file_path: Path, content: str, error_var: str, call_line: int) -> Optional[str]:
        """Trace the source function of error variable"""
        lines = content.split('\n')
        
        # Search upward from call line for error variable assignment
        for i in range(call_line - 1, -1, -1):
            line = lines[i]
            line_stripped = line.strip()
            
            # Skip empty lines and comments
            if not line_stripped or line_stripped.startswith('//'):
                continue
            
            # Match pattern: resp, err := FunctionName(...) or resp, err = FunctionName(...)
            # First try matching two variables case
            two_var_pattern = re.compile(
                r'(\w+)\s*,\s*(\w+)\s*(?::=|=)\s*(\w+)\s*\('
            )
            match = two_var_pattern.search(line)
            if match:
                var1, var2, func_name = match.groups()
                if error_var == var1 or error_var == var2:
                    return func_name
            
            # Match more variables case
            multi_assign_pattern = re.compile(
                r'((?:\w+\s*,\s*)+?\w+)\s*(?::=|=)\s*(\w+)\s*\('
            )
            match = multi_assign_pattern.search(line)
            if match:
                vars_part = match.group(1).strip()
                func_name = match.group(2)
                vars_list = [v.strip() for v in vars_part.split(',')]
                if error_var in vars_list:
                    return func_name
            
            # Check single variable assignment
            single_assign_pattern = re.compile(
                rf'^{error_var}\s*(?::=|=)\s*(\w+)\s*\('
            )
            single_match = single_assign_pattern.search(line_stripped)
            if single_match:
                return single_match.group(1)
        
        return None
    
    def check_function_formats_error(self, func_key: str) -> Optional[int]:
        """Check whether function formats error
        Returns the line number where formatting operation is located, or None if no formatting
        """
        if func_key in self.checked_functions:
            return None
        
        if func_key not in self.function_definitions:
            return None
        
        func_info = self.function_definitions[func_key]
        func_body = func_info['body']
        full_content = func_info['full_content']
        
        # Calculate function body start position in full file
        func_start_pos = full_content.find(func_body)
        if func_start_pos == -1:
            func_start_pos = 0
        
        lines = func_body.split('\n')
        
        # Check if contains fmt.Errorf
        if re.search(r'fmt\.Errorf\s*\(', func_body):
            for i, line in enumerate(lines):
                if 'fmt.Errorf' in line:
                    if 'return' in line:
                        fmt_pos_in_line = line.find('fmt.Errorf')
                        line_start_in_body = len('\n'.join(lines[:i]))
                        fmt_pos_in_body = line_start_in_body + fmt_pos_in_line
                        actual_pos = func_start_pos + fmt_pos_in_body
                        actual_line = full_content[:actual_pos].count('\n') + 1
                        self.checked_functions.add(func_key)
                        return actual_line
                    # Check if next line is return
                    if i < len(lines) - 1:
                        next_line = lines[i + 1].strip()
                        if next_line.startswith('return') and 'fmt.Errorf' not in next_line:
                            fmt_pos_in_line = line.find('fmt.Errorf')
                            line_start_in_body = len('\n'.join(lines[:i]))
                            fmt_pos_in_body = line_start_in_body + fmt_pos_in_line
                            actual_pos = func_start_pos + fmt_pos_in_body
                            actual_line = full_content[:actual_pos].count('\n') + 1
                            self.checked_functions.add(func_key)
                            return actual_line
        
        # Check fmt.Sprintf + errors.New combination
        sprintf_pattern = re.compile(r'fmt\.Sprintf\s*\([^)]+\)')
        if sprintf_pattern.search(func_body):
            for i, line in enumerate(lines):
                if sprintf_pattern.search(line):
                    if 'errors.New' in line:
                        sprintf_pos_in_line = line.find('fmt.Sprintf')
                        line_start_in_body = len('\n'.join(lines[:i]))
                        sprintf_pos_in_body = line_start_in_body + sprintf_pos_in_line
                        actual_pos = func_start_pos + sprintf_pos_in_body
                        actual_line = full_content[:actual_pos].count('\n') + 1
                        self.checked_functions.add(func_key)
                        return actual_line
                    if i < len(lines) - 1:
                        next_line = lines[i + 1]
                        if 'errors.New' in next_line or ('return' in next_line and 'errors.New' in next_line):
                            sprintf_pos_in_line = line.find('fmt.Sprintf')
                            line_start_in_body = len('\n'.join(lines[:i]))
                            sprintf_pos_in_body = line_start_in_body + sprintf_pos_in_line
                            actual_pos = func_start_pos + sprintf_pos_in_body
                            actual_line = full_content[:actual_pos].count('\n') + 1
                            self.checked_functions.add(func_key)
                            return actual_line
        
        # Check fmt.Errorf variants
        if re.search(r'fmt\.Errorf\s*\([^)]*%[sdvf]', func_body):
            for i, line in enumerate(lines):
                match = re.search(r'fmt\.Errorf\s*\([^)]*%[sdvf]', line)
                if match:
                    fmt_pos_in_line = match.start()
                    line_start_in_body = len('\n'.join(lines[:i]))
                    fmt_pos_in_body = line_start_in_body + fmt_pos_in_line
                    actual_pos = func_start_pos + fmt_pos_in_body
                    actual_line = full_content[:actual_pos].count('\n') + 1
                    self.checked_functions.add(func_key)
                    return actual_line
        
        # Check return fmt.Errorf(...) pattern
        if re.search(r'return\s+fmt\.Errorf\s*\(', func_body):
            for i, line in enumerate(lines):
                match = re.search(r'return\s+fmt\.Errorf\s*\(', line)
                if match:
                    fmt_pos_in_line = match.start() + len('return ')
                    line_start_in_body = len('\n'.join(lines[:i]))
                    fmt_pos_in_body = line_start_in_body + fmt_pos_in_line
                    actual_pos = func_start_pos + fmt_pos_in_body
                    actual_line = full_content[:actual_pos].count('\n') + 1
                    self.checked_functions.add(func_key)
                    return actual_line
        
        # Check err = fmt.Errorf(...) then return err pattern
        if re.search(r'\w+\s*[:=]\s*fmt\.Errorf\s*\(', func_body):
            for i, line in enumerate(lines):
                match = re.search(r'\w+\s*[:=]\s*fmt\.Errorf\s*\(', line)
                if match:
                    var_match = re.search(r'(\w+)\s*[:=]\s*fmt\.Errorf', line)
                    if var_match:
                        var_name = var_match.group(1)
                        for j in range(i + 1, min(i + 5, len(lines))):
                            if f'return {var_name}' in lines[j] or f'return nil, {var_name}' in lines[j]:
                                fmt_pos_in_line = match.start()
                                line_start_in_body = len('\n'.join(lines[:i]))
                                fmt_pos_in_body = line_start_in_body + fmt_pos_in_line
                                actual_pos = func_start_pos + fmt_pos_in_body
                                actual_line = full_content[:actual_pos].count('\n') + 1
                                self.checked_functions.add(func_key)
                                return actual_line
        
        self.checked_functions.add(func_key)
        return None
    
    def get_function_key(self, file_path: Path, func_name: str) -> Optional[str]:
        """Get the complete key name of function"""
        key = f"{file_path}:{func_name}"
        if key in self.function_definitions:
            return key
        
        # If not found, try searching in all files
        for func_key in self.function_definitions:
            if self.function_definitions[func_key]['name'] == func_name:
                return func_key
        
        return None
    
    def check_file(self, file_path: Path, root_dir: Path):
        """Check a single file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            print(f"Warning: Failed to read {file_path}: {e}", file=__import__('sys').stderr)
            return
        
        # Extract function definitions (if not already extracted)
        if file_path not in [Path(k.split(':')[0]) for k in self.function_definitions.keys()]:
            self.extract_function_definitions(file_path, content)
        
        # Find CheckDeletedDiag calls
        calls = self.find_check_deleted_calls(file_path, content)
        
        for call_line, error_var in calls:
            # Trace error variable source
            source_func = self.trace_error_source(file_path, content, error_var, call_line)
            
            if source_func:
                # Get complete key name of function
                func_key = self.get_function_key(file_path, source_func)
                
                if func_key and func_key not in self.reported_functions:
                    format_line = self.check_function_formats_error(func_key)
                    if format_line is not None:
                        relative_path = os.path.relpath(file_path, root_dir)
                        
                        self.add_issue(
                            file_path=relative_path,
                            line_number=format_line,
                            message=(
                                "Formatting the `error` argument of the `CheckDeleted` method is prohibited. "
                                "It will corrupt the original error type, causing the method to fail to effectively "
                                "recognize the error content."
                            ),
                            function_name=source_func
                        )
                        self.reported_functions.add(func_key)
    
    def check(self, root_dir: Path) -> List[Issue]:
        """Execute rule check"""
        self.clear_issues()
        
        root_path = Path(root_dir)
        go_files = self.find_go_files(root_path)
        
        # First pass: extract all function definitions
        for file_path in go_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.extract_function_definitions(file_path, content)
            except Exception as e:
                print(f"Warning: Failed to process {file_path}: {e}", file=__import__('sys').stderr)
        
        # Second pass: check CheckDeletedDiag calls
        for file_path in go_files:
            self.check_file(file_path, root_path)
        
        return self.get_issues()
