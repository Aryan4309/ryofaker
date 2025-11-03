"""
Regression Testing Provider
============================

Generate fixed, seeded datasets for regression testing:
- Reproducible test data
- Known-good datasets
- Golden master data
"""

from faker import Faker
from faker.providers import BaseProvider


class Provider(BaseProvider):
    """
    Provider for regression testing with fixed seeds.
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> rf = RyoFaker()
        >>> 
        >>> # Always generates same data with same seed
        >>> data = rf.regression_dataset('user_profile', seed=12345)
        >>> 
        >>> # Predefined test datasets
        >>> golden_data = rf.golden_master('customer_order')
    """
    
    # Predefined regression test datasets
    GOLDEN_DATASETS = {
        'user_profile': {
            'seed': 12345,
            'rows': 100,
            'schema': {
                'id': 'uuid4',
                'name': 'name',
                'email': 'email',
                'age': {'provider': 'random_int', 'args': {'min': 18, 'max': 80}},
            }
        },
        'customer_order': {
            'seed': 54321,
            'rows': 500,
            'schema': {
                'order_id': 'uuid4',
                'customer_name': 'name',
                'amount': {'provider': 'pydecimal', 'args': {'left_digits': 4, 'right_digits': 2}},
                'order_date': 'date_this_year',
            }
        },
        'product_catalog': {
            'seed': 99999,
            'rows': 200,
            'schema': {
                'sku': 'bothify',
                'product_name': 'catch_phrase',
                'price': {'provider': 'pydecimal', 'args': {'left_digits': 3, 'right_digits': 2}},
                'category': {'provider': 'random_element', 'args': {'elements': ['Electronics', 'Clothing', 'Food']}},
            }
        },
    }
    
    def regression_dataset(self, name: str, seed: int = None, rows: int = None) -> list:
        """
        Generate fixed regression test dataset.
        
        Args:
            name: Dataset name
            seed: Random seed (uses predefined if None)
            rows: Number of rows (uses predefined if None)
        
        Returns:
            list: Fixed dataset
        
        Example:
            >>> data = rf.regression_dataset('user_profile')
            >>> # Always returns same 100 users
        """
        if name not in self.GOLDEN_DATASETS:
            raise ValueError(f"Unknown dataset: {name}. Available: {list(self.GOLDEN_DATASETS.keys())}")
        
        config = self.GOLDEN_DATASETS[name]
        seed = seed or config['seed']
        rows = rows or config['rows']
        schema = config['schema']
        
        # Create new Faker instance with fixed seed
        fake = Faker()
        Faker.seed(seed)
        
        # Generate data
        data = []
        for _ in range(rows):
            row = {}
            for col_name, col_spec in schema.items():
                if isinstance(col_spec, str):
                    # Simple provider name
                    provider = getattr(fake, col_spec)
                    row[col_name] = provider()
                elif isinstance(col_spec, dict):
                    # Provider with arguments
                    provider_name = col_spec['provider']
                    args = col_spec.get('args', {})
                    provider = getattr(fake, provider_name)
                    row[col_name] = provider(**args)
            data.append(row)
        
        return data
    
    def golden_master(self, name: str) -> list:
        """
        Get golden master dataset.
        
        Alias for regression_dataset with predefined settings.
        
        Args:
            name: Dataset name
        
        Returns:
            list: Golden master data
        
        Example:
            >>> data = rf.golden_master('customer_order')
        """
        return self.regression_dataset(name)
    
    def seeded_value(self, provider_name: str, seed: int, *args, **kwargs):
        """
        Generate single value with fixed seed.
        
        Args:
            provider_name: Faker provider method name
            seed: Random seed
            *args: Provider arguments
            **kwargs: Provider keyword arguments
        
        Returns:
            Generated value
        
        Example:
            >>> name = rf.seeded_value('name', seed=42)
            >>> # Always returns same name for seed 42
        """
        fake = Faker()
        Faker.seed(seed)
        
        provider = getattr(fake, provider_name)
        return provider(*args, **kwargs)
    
    def deterministic_sequence(self, provider_name: str, seed: int, count: int) -> list:
        """
        Generate deterministic sequence of values.
        
        Args:
            provider_name: Provider method name
            seed: Random seed
            count: Number of values
        
        Returns:
            list: Sequence of values
        
        Example:
            >>> names = rf.deterministic_sequence('name', seed=12345, count=10)
            >>> # Always returns same 10 names
        """
        fake = Faker()
        Faker.seed(seed)
        
        provider = getattr(fake, provider_name)
        return [provider() for _ in range(count)]
    
    def snapshot_data(self, name: str, data: list) -> None:
        """
        Save data as snapshot for future regression tests.
        
        Args:
            name: Snapshot name
            data: Data to snapshot
        
        Example:
            >>> rf.snapshot_data('test_users_v1', user_data)
        """
        import json
        import os
        
        snapshots_dir = os.path.join(os.getcwd(), '.ryofaker_snapshots')
        os.makedirs(snapshots_dir, exist_ok=True)
        
        snapshot_file = os.path.join(snapshots_dir, f"{name}.json")
        
        with open(snapshot_file, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def load_snapshot(self, name: str) -> list:
        """
        Load previously saved snapshot.
        
        Args:
            name: Snapshot name
        
        Returns:
            list: Snapshot data
        
        Example:
            >>> data = rf.load_snapshot('test_users_v1')
        """
        import json
        import os
        
        snapshots_dir = os.path.join(os.getcwd(), '.ryofaker_snapshots')
        snapshot_file = os.path.join(snapshots_dir, f"{name}.json")
        
        if not os.path.exists(snapshot_file):
            raise FileNotFoundError(f"Snapshot not found: {name}")
        
        with open(snapshot_file, 'r') as f:
            return json.load(f)
