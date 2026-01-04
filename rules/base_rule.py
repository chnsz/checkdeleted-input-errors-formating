"""
Base Rule Class
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional
from pathlib import Path


@dataclass
class Issue:
    """Issue record"""
    rule_id: str
    file_path: str
    line_number: int
    message: str
    function_name: Optional[str] = None
    additional_info: Optional[dict] = None


class BaseRule(ABC):
    """Base rule class"""
    
    def __init__(self, rule_id: str, rule_name: str, description: str):
        """
        Initialize rule
        
        Args:
            rule_id: Rule ID, e.g., "CQ.001"
            rule_name: Rule name
            description: Rule description
        """
        self.rule_id = rule_id
        self.rule_name = rule_name
        self.description = description
        self.issues: List[Issue] = []
    
    @abstractmethod
    def check(self, root_dir: Path) -> List[Issue]:
        """
        Execute rule check
        
        Args:
            root_dir: Root directory to check
            
        Returns:
            List of discovered issues
        """
        pass
    
    def add_issue(self, file_path: str, line_number: int, message: str, 
                  function_name: Optional[str] = None, 
                  additional_info: Optional[dict] = None):
        """
        Add an issue
        
        Args:
            file_path: File path (relative path)
            line_number: Line number
            message: Error message
            function_name: Function name (optional)
            additional_info: Additional information (optional)
        """
        issue = Issue(
            rule_id=self.rule_id,
            file_path=file_path,
            line_number=line_number,
            message=message,
            function_name=function_name,
            additional_info=additional_info
        )
        self.issues.append(issue)
    
    def get_issues(self) -> List[Issue]:
        """Get all issues"""
        return self.issues
    
    def clear_issues(self):
        """Clear issue list"""
        self.issues.clear()
