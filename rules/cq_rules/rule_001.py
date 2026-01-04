"""
CQ.001: Prohibiting Formatting of the `error` Argument of the `CheckDeletedDiag` Method

This rule checks whether the `error` parameter used by the `CheckDeletedDiag` method in Terraform Provider code is formatted.
If the `error` parameter is formatted (e.g., using `fmt.Errorf`), it will corrupt the original error type,
causing the method to fail to effectively recognize the error content.
"""
import os
import re
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path
from typing import List, Optional, Set, Tuple, Dict
import multiprocessing

from rules.base_rule import BaseRule, Issue


def _extract_functions_from_file(file_path_str: str) -> Dict[str, dict]:
    """Extract function definitions from a single file (for parallel processing)"""
    file_path = Path(file_path_str)
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception:
        return {}
    
    functions = {}
    
    # Match function definition: func FunctionName(...) (...)
    func_pattern = re.compile(
        r'^func\s+(\w+)\s*\([^)]*\)\s*(?:\([^)]*\))?',
        re.MULTILINE
    )
    
    for match in func_pattern.finditer(content):
        func_name = match.group(1)
        line_num = content[:match.start()].count('\n') + 1
        
        # Extract function body
        func_start = match.start()
        func_end = _find_function_end(content, func_start)
        func_body = content[func_start:func_end]
        
        # Calculate line offset for function body
        lines_before_func = content[:func_start].split('\n')
        func_body_start_line = len(lines_before_func)
        
        functions[f"{file_path}:{func_name}"] = {
            'name': func_name,
            'file': str(file_path),
            'line': line_num,
            'body': func_body,
            'file_path': file_path,
            'body_start_line': func_body_start_line
        }
    
    return functions


def _find_function_end(content: str, start_pos: int) -> int:
    """Find the end position of function body"""
    # Simplified method: find the first '{' after function signature, then find matching '}'
    brace_start = -1
    paren_count = 0
    in_string = False
    string_char = None
    
    # Safety limit to prevent infinite loops
    max_search = min(start_pos + 1000000, len(content))
    
    # Start searching from function definition
    i = start_pos
    while i < max_search:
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
    # Reset string state for second loop
    in_string = False
    string_char = None
    
    # Safety limit for second loop
    max_search_brace = min(brace_start + 1000000, len(content))
    
    while pos < max_search_brace:
        char = content[pos]
        
        # Handle string literals
        if not in_string and char in ('"', '`', '\''):
            in_string = True
            string_char = char
            pos += 1
            continue
        elif in_string and char == string_char:
            # For backtick strings, no escape needed
            if char == '`':
                in_string = False
                string_char = None
                pos += 1
                continue
            # For other strings, check if escaped
            if pos > 0 and content[pos-1] == '\\':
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


def _check_file_for_issues(args: Tuple[str, str, Dict[str, dict]]) -> List[dict]:
    """Check a single file for issues (for parallel processing)"""
    file_path_str, root_dir_str, function_definitions = args
    file_path = Path(file_path_str)
    root_dir = Path(root_dir_str)
    
    issues = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception:
        return issues
    
    # Find CheckDeletedDiag calls
    pattern = re.compile(
        r'(?:common\.)?CheckDeletedDiag\s*\(\s*\w+\s*,\s*(\w+)\s*,',
        re.MULTILINE
    )
    
    calls = []
    for match in pattern.finditer(content):
        error_var = match.group(1)
        line_num = content[:match.start()].count('\n') + 1
        calls.append((line_num, error_var))
    
    # Trace error source for each call
    for call_line, error_var in calls:
        source_func = _trace_error_source(content, error_var, call_line)
        
        if source_func:
            func_key = _get_function_key(str(file_path), source_func, function_definitions)
            
            if func_key and func_key in function_definitions:
                format_line = _check_function_formats_error(func_key, function_definitions)
                if format_line is not None:
                    relative_path = os.path.relpath(file_path, root_dir)
                    issues.append({
                        'file_path': relative_path,
                        'line_number': format_line,
                        'message': (
                            "Formatting the `error` argument of the `CheckDeleted` method is prohibited. "
                            "It will corrupt the original error type, causing the method to fail to effectively "
                            "recognize the error content."
                        ),
                        'function_name': source_func
                    })
    
    return issues


def _trace_error_source(content: str, error_var: str, call_line: int) -> Optional[str]:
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


def _get_function_key(file_path_str: str, func_name: str, function_definitions: Dict[str, dict]) -> Optional[str]:
    """Get the complete key name of function"""
    file_path = Path(file_path_str)
    key = f"{file_path}:{func_name}"
    if key in function_definitions:
        return key
    
    # Try searching only in the same file
    file_str = str(file_path)
    for func_key in function_definitions:
        if func_key.startswith(file_str + ':') and function_definitions[func_key]['name'] == func_name:
            return func_key
    
    return None


def _check_function_formats_error(func_key: str, function_definitions: Dict[str, dict]) -> Optional[int]:
    """Check whether function formats error"""
    if func_key not in function_definitions:
        return None
    
    func_info = function_definitions[func_key]
    func_body = func_info['body']
    body_start_line = func_info['body_start_line']
    
    lines = func_body.split('\n')
    
    # Check if contains fmt.Errorf
    if re.search(r'fmt\.Errorf\s*\(', func_body):
        for i, line in enumerate(lines):
            if 'fmt.Errorf' in line:
                if 'return' in line:
                    return body_start_line + i
                # Check if next line is return
                if i < len(lines) - 1:
                    next_line = lines[i + 1].strip()
                    if next_line.startswith('return') and 'fmt.Errorf' not in next_line:
                        return body_start_line + i
    
    # Check fmt.Sprintf + errors.New combination
    sprintf_pattern = re.compile(r'fmt\.Sprintf\s*\([^)]+\)')
    if sprintf_pattern.search(func_body):
        for i, line in enumerate(lines):
            if sprintf_pattern.search(line):
                if 'errors.New' in line:
                    return body_start_line + i
                if i < len(lines) - 1:
                    next_line = lines[i + 1]
                    if 'errors.New' in next_line or ('return' in next_line and 'errors.New' in next_line):
                        return body_start_line + i
    
    # Check fmt.Errorf variants
    if re.search(r'fmt\.Errorf\s*\([^)]*%[sdvf]', func_body):
        for i, line in enumerate(lines):
            match = re.search(r'fmt\.Errorf\s*\([^)]*%[sdvf]', line)
            if match:
                return body_start_line + i
    
    # Check return fmt.Errorf(...) pattern
    if re.search(r'return\s+fmt\.Errorf\s*\(', func_body):
        for i, line in enumerate(lines):
            match = re.search(r'return\s+fmt\.Errorf\s*\(', line)
            if match:
                return body_start_line + i
    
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
                            return body_start_line + i
    
    return None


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
        # Cache file contents to avoid re-reading
        self.file_cache: Dict[str, str] = {}
    
    def find_go_files(self, root_dir: Path) -> List[Path]:
        """Find all Go files"""
        import sys
        go_files = []
        count = 0
        for path in root_dir.rglob("*.go"):
            count += 1
            # Skip vendor directory and test files
            if "vendor" not in str(path) and not path.name.endswith("_test.go"):
                go_files.append(path)
            if count % 1000 == 0:
                print(f"    [DEBUG] Scanned {count} files, found {len(go_files)} valid files...", flush=True)
                sys.stdout.flush()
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
            func_end = _find_function_end(content, func_start)
            func_body = content[func_start:func_end]
            
            # Calculate line offset for function body within the file
            lines_before_func = content[:func_start].split('\n')
            func_body_start_line = len(lines_before_func)
            
            self.function_definitions[f"{file_path}:{func_name}"] = {
                'name': func_name,
                'file': str(file_path),
                'line': line_num,
                'body': func_body,
                'file_path': file_path,
                'body_start_line': func_body_start_line  # Line number where function body starts
            }
    
    def check_file(self, file_path: Path, root_dir: Path):
        """Check a single file"""
        # Use cached content if available
        file_str = str(file_path)
        if file_str not in self.file_cache:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    self.file_cache[file_str] = f.read()
            except Exception as e:
                print(f"Warning: Failed to read {file_path}: {e}", file=__import__('sys').stderr)
                return
        
        content = self.file_cache[file_str]
        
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
        return _trace_error_source(content, error_var, call_line)
    
    def check_function_formats_error(self, func_key: str) -> Optional[int]:
        """Check whether function formats error"""
        return _check_function_formats_error(func_key, self.function_definitions)
    
    def get_function_key(self, file_path: Path, func_name: str) -> Optional[str]:
        """Get the complete key name of function"""
        return _get_function_key(str(file_path), func_name, self.function_definitions)
    
    def check(self, root_dir: Path) -> List[Issue]:
        """Execute rule check with parallel processing"""
        import sys
        sys.stdout.flush()
        sys.stderr.flush()
        
        self.clear_issues()
        self.file_cache.clear()
        
        root_path = Path(root_dir)
        print(f"  [DEBUG] Finding Go files in {root_path}...", flush=True)
        go_files = self.find_go_files(root_path)
        
        total_files = len(go_files)
        print(f"  Found {total_files} Go file(s) to process", flush=True)
        
        # Determine optimal worker count
        max_workers = min(multiprocessing.cpu_count() or 4, 8)  # Limit to 8 workers max
        
        # First pass: extract all function definitions (parallel)
        print(f"  Extracting function definitions (using {max_workers} workers)...", flush=True)
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_file = {
                executor.submit(_extract_functions_from_file, str(file_path)): file_path
                for file_path in go_files
            }
            
            processed = 0
            for future in as_completed(future_to_file):
                file_path = future_to_file[future]
                try:
                    functions = future.result()
                    self.function_definitions.update(functions)
                    processed += 1
                    if processed % 100 == 0:
                        print(f"    Processed {processed}/{total_files} files...", flush=True)
                except Exception as e:
                    print(f"Warning: Failed to process {file_path}: {e}", file=sys.stderr)
                    sys.stderr.flush()
                    processed += 1
        
        print(f"  Extracted {len(self.function_definitions)} function definition(s)", flush=True)
        
        # Cache file contents for second pass
        print("  Caching file contents...", flush=True)
        for file_path in go_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    self.file_cache[str(file_path)] = f.read()
            except Exception:
                pass
        
        # Second pass: check CheckDeletedDiag calls (parallel)
        print(f"  Checking CheckDeletedDiag calls (using {max_workers} workers)...", flush=True)
        
        # Prepare arguments for parallel processing
        check_args = [
            (str(file_path), str(root_path), self.function_definitions)
            for file_path in go_files
        ]
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_file = {
                executor.submit(_check_file_for_issues, args): args[0]
                for args in check_args
            }
            
            processed = 0
            reported_funcs = set()
            for future in as_completed(future_to_file):
                file_path_str = future_to_file[future]
                try:
                    issues = future.result()
                    for issue_data in issues:
                        func_key = f"{issue_data.get('file_path', '')}:{issue_data.get('function_name', '')}"
                        if func_key not in reported_funcs:
                            self.add_issue(
                                file_path=issue_data['file_path'],
                                line_number=issue_data['line_number'],
                                message=issue_data['message'],
                                function_name=issue_data.get('function_name')
                            )
                            reported_funcs.add(func_key)
                    processed += 1
                    if processed % 100 == 0:
                        print(f"    Checked {processed}/{total_files} files...", flush=True)
                except Exception as e:
                    print(f"Warning: Failed to check {file_path_str}: {e}", file=sys.stderr)
                    sys.stderr.flush()
                    processed += 1
        
        print(f"  [DEBUG] Check completed, returning {len(self.get_issues())} issues", flush=True)
        return self.get_issues()
