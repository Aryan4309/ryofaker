"""
Jupyter Magic Commands for RyoFaker
====================================

IPython magic commands for interactive data generation.

Installation:
    %load_ext ryofaker.contrib.jupyter.magic

Magic Commands:
    - %ryofaker: Line magic for single value generation
    - %%ryofaker: Cell magic for bulk data generation

Examples:
    # Line magic
    %ryofaker name
    %ryofaker email
    
    # Cell magic
    %%ryofaker users 100 --format=dataframe
    name: name
    email: email
    age: random_int min=18 max=80
"""

from typing import Any, Dict, List

try:
    from IPython.core.magic import Magics, cell_magic, line_magic, magics_class
    from IPython.core.magic_arguments import argument, magic_arguments, parse_argstring
    IPYTHON_AVAILABLE = True
except ImportError:
    IPYTHON_AVAILABLE = False

from ryofaker import RyoFaker


if IPYTHON_AVAILABLE:
    @magics_class
    class RyoFakerMagics(Magics):
        """
        RyoFaker magic commands for Jupyter/IPython.
        
        Load with:
            %load_ext ryofaker.contrib.jupyter.magic
        """
        
        def __init__(self, shell):
            """Initialize magic commands."""
            super().__init__(shell)
            self.rf = RyoFaker()
            self._last_generated = None
        
        @line_magic
        @magic_arguments()
        @argument('provider', type=str, help='Provider method name')
        @argument('args', nargs='*', help='Provider arguments')
        @argument('--seed', type=int, default=None, help='Random seed')
        @argument('--locale', type=str, default=None, help='Locale')
        def ryofaker(self, line):
            """
            Generate single value using RyoFaker.
            
            Usage:
                %ryofaker name
                %ryofaker email
                %ryofaker random_int min=1 max=100
                %ryofaker name --seed=42
                %ryofaker name --locale=en_IN
            """
            args = parse_argstring(self.ryofaker, line)
            
            # Set seed if provided
            if args.seed is not None:
                self.rf.seed_instance(args.seed)
            
            # Change locale if provided
            if args.locale is not None:
                self.rf = RyoFaker(locale=args.locale)
            
            # Get provider
            provider_name = args.provider
            if not hasattr(self.rf, provider_name):
                return f"Error: Provider '{provider_name}' not found"
            
            provider = getattr(self.rf, provider_name)
            
            # Parse arguments
            kwargs = {}
            for arg in args.args:
                if '=' in arg:
                    key, value = arg.split('=', 1)
                    # Try to convert to appropriate type
                    try:
                        value = int(value)
                    except ValueError:
                        try:
                            value = float(value)
                        except ValueError:
                            pass
                    kwargs[key] = value
            
            # Generate value
            try:
                result = provider(**kwargs)
                self._last_generated = result
                return result
            except Exception as e:
                return f"Error: {e}"
        
        @cell_magic
        @magic_arguments()
        @argument('variable', type=str, help='Variable name to store result')
        @argument('count', type=int, default=10, help='Number of rows to generate')
        @argument('--format', type=str, default='dict', choices=['dict', 'dataframe', 'json'], help='Output format')
        @argument('--seed', type=int, default=None, help='Random seed')
        @argument('--locale', type=str, default=None, help='Locale')
        @argument('--progress', action='store_true', help='Show progress bar')
        def ryofaker(self, line, cell):
            """
            Generate bulk data from schema definition.
            
            Usage:
                %%ryofaker users 100 --format=dataframe
                name: name
                email: email
                age: random_int min=18 max=80
                
                %%ryofaker orders 500 --seed=42
                order_id: uuid4
                amount: pydecimal left_digits=4 right_digits=2
                date: date_this_year
            """
            args = parse_argstring(self.ryofaker, line)
            
            # Set seed if provided
            if args.seed is not None:
                self.rf.seed_instance(args.seed)
            
            # Change locale if provided
            if args.locale is not None:
                self.rf = RyoFaker(locale=args.locale)
            
            # Parse schema from cell
            schema = self._parse_schema(cell)
            
            # Generate data
            data = self._generate_data(schema, args.count, args.progress)
            
            # Format output
            if args.format == 'dataframe':
                try:
                    import pandas as pd
                    result = pd.DataFrame(data)
                except ImportError:
                    result = data
                    print("Warning: pandas not available, returning dict")
            elif args.format == 'json':
                import json
                result = json.dumps(data, indent=2, default=str)
            else:
                result = data
            
            # Store in variable
            self.shell.user_ns[args.variable] = result
            
            return result
        
        def _parse_schema(self, cell: str) -> Dict[str, Any]:
            """Parse schema from cell content."""
            schema = {}
            
            for line in cell.strip().split('\n'):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                if ':' not in line:
                    continue
                
                col_name, spec = line.split(':', 1)
                col_name = col_name.strip()
                spec = spec.strip()
                
                # Parse spec
                parts = spec.split()
                provider = parts[0]
                
                # Parse arguments
                kwargs = {}
                for part in parts[1:]:
                    if '=' in part:
                        key, value = part.split('=', 1)
                        # Convert to appropriate type
                        try:
                            value = int(value)
                        except ValueError:
                            try:
                                value = float(value)
                            except ValueError:
                                pass
                        kwargs[key] = value
                
                if kwargs:
                    schema[col_name] = {
                        'provider': provider,
                        'args': kwargs,
                    }
                else:
                    schema[col_name] = provider
            
            return schema
        
        def _generate_data(self, schema: Dict[str, Any], count: int, show_progress: bool = False) -> List[Dict]:
            """Generate data from schema."""
            data = []
            
            # Progress bar
            iterator = range(count)
            if show_progress:
                try:
                    from tqdm import tqdm
                    iterator = tqdm(iterator, desc="Generating")
                except ImportError:
                    pass
            
            for _ in iterator:
                row = {}
                for col_name, col_spec in schema.items():
                    if isinstance(col_spec, str):
                        # Simple provider name
                        provider = getattr(self.rf, col_spec)
                        row[col_name] = provider()
                    elif isinstance(col_spec, dict):
                        # Provider with arguments
                        provider_name = col_spec['provider']
                        args = col_spec.get('args', {})
                        provider = getattr(self.rf, provider_name)
                        row[col_name] = provider(**args)
                data.append(row)
            
            return data
        
        @line_magic
        def ryofaker_last(self, line):
            """Return the last generated value."""
            return self._last_generated
        
        @line_magic
        def ryofaker_seed(self, line):
            """Set global seed for RyoFaker instance."""
            try:
                seed = int(line.strip())
                self.rf.seed_instance(seed)
                return f"Seed set to {seed}"
            except ValueError:
                return "Error: Invalid seed value"
        
        @line_magic
        def ryofaker_locale(self, line):
            """Change RyoFaker locale."""
            locale = line.strip()
            self.rf = RyoFaker(locale=locale)
            return f"Locale changed to {locale}"
        
        @line_magic
        def ryofaker_help(self, line):
            """Show help for RyoFaker magic commands."""
            help_text = """
RyoFaker Magic Commands
=======================

Line Magics:
    %ryofaker <provider> [args]        Generate single value
    %ryofaker_seed <seed>              Set random seed
    %ryofaker_locale <locale>          Change locale
    %ryofaker_last                     Return last generated value
    %ryofaker_help                     Show this help

Cell Magics:
    %%ryofaker <var> <count> [options]
    Generate bulk data from schema

Examples:
    # Single value
    %ryofaker name
    %ryofaker email
    %ryofaker random_int min=1 max=100
    
    # Bulk data
    %%ryofaker users 100 --format=dataframe
    name: name
    email: email
    age: random_int min=18 max=80
    
    # With seed
    %ryofaker_seed 42
    %ryofaker name  # Always same result
    
    # Change locale
    %ryofaker_locale en_IN
    %ryofaker name  # Indian name
"""
            return help_text
    
    # Extension load/unload functions for when IPython IS available
    def load_ipython_extension(ipython):
        """
        Load the extension in IPython.
        
        Usage:
            %load_ext ryofaker.contrib.jupyter.magic
        """
        ipython.register_magics(RyoFakerMagics)
        print("RyoFaker magic commands loaded. Type %ryofaker_help for usage.")
    
    def unload_ipython_extension(ipython):
        """Unload the extension."""
        pass

else:
    # IPython NOT available - define stub functions
    def load_ipython_extension(ipython):
        """Stub function when IPython not available."""
        print("Error: IPython not available. Install with: pip install ipython")
    
    def unload_ipython_extension(ipython):
        """Stub function when IPython not available."""
        pass
