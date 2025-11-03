"""
JSON Emitter - JSON/JSONL File Output
======================================

Write data to JSON or JSONL (JSON Lines) files.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Union


class JSONEmitter:
    """
    Write data to JSON or JSONL files.
    
    Formats:
    - JSON: Pretty-printed JSON array
    - JSONL: One JSON object per line (for streaming)
    
    Example:
        >>> emitter = JSONEmitter()
        >>> 
        >>> # Write as JSON
        >>> emitter.emit(data, output='data.json', format='json')
        >>> 
        >>> # Write as JSONL
        >>> emitter.emit(data, output='data.jsonl', format='jsonl')
    """
    
    def emit(
        self,
        data: Union[List[Dict], Dict[str, List[Dict]]],
        output: str,
        format: str = 'json',
        indent: int = 2,
        **kwargs: Any,
    ) -> str:
        """
        Write data to JSON/JSONL file(s).
        
        Args:
            data: Data to write
            output: Output file path or directory
            format: 'json' or 'jsonl'
            indent: Indentation for JSON (ignored for JSONL)
            **kwargs: Additional json.dump parameters
        
        Returns:
            str: Output path
        
        Example:
            >>> emitter.emit(data, output='data.json', format='json', indent=4)
        """
        output_path = Path(output)
        
        # Single table
        if isinstance(data, list):
            if format == 'jsonl':
                self._write_jsonl(data, output_path, **kwargs)
            else:
                self._write_json(data, output_path, indent, **kwargs)
            return str(output_path)
        
        # Multiple tables
        elif isinstance(data, dict):
            output_path.mkdir(parents=True, exist_ok=True)
            
            for table_name, table_data in data.items():
                if format == 'jsonl':
                    table_path = output_path / f"{table_name}.jsonl"
                    self._write_jsonl(table_data, table_path, **kwargs)
                else:
                    table_path = output_path / f"{table_name}.json"
                    self._write_json(table_data, table_path, indent, **kwargs)
            
            return str(output_path)
        
        else:
            raise ValueError(f"Unsupported data type: {type(data)}")
    
    def _write_json(
        self,
        data: List[Dict],
        path: Path,
        indent: int,
        **kwargs: Any,
    ) -> None:
        """Write data as pretty-printed JSON array."""
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent, ensure_ascii=False, **kwargs)
    
    def _write_jsonl(
        self,
        data: List[Dict],
        path: Path,
        **kwargs: Any,
    ) -> None:
        """Write data as JSONL (one JSON object per line)."""
        with open(path, 'w', encoding='utf-8') as f:
            for record in data:
                json.dump(record, f, ensure_ascii=False, **kwargs)
                f.write('\n')
    
    def __repr__(self) -> str:
        """String representation."""
        return "<JSONEmitter(format=json)>"
