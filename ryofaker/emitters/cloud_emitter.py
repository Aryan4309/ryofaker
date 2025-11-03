"""
Cloud Emitter - OCI/Azure/S3 Uploader
======================================

Upload generated data to cloud storage.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from ryofaker.config import CLOUD_PROVIDERS, DEFAULT_CLOUD_PROVIDER
from ryofaker.exceptions import CloudStorageError


class CloudEmitter:
    """
    Upload data to cloud storage (OCI/Azure/AWS S3).
    
    Supported providers:
    - Oracle Cloud Infrastructure (OCI)
    - Azure Blob Storage
    - AWS S3
    
    Example:
        >>> emitter = CloudEmitter(provider='oci')
        >>> 
        >>> # Upload to OCI Object Storage
        >>> emitter.emit(
        ...     data,
        ...     output='oci://bucket-name/path/to/data.parquet',
        ...     config={
        ...         'config_file': '~/.oci/config',
        ...         'profile': 'DEFAULT',
        ...     }
        ... )
    """
    
    def __init__(self, provider: str = DEFAULT_CLOUD_PROVIDER):
        """
        Initialize cloud emitter.
        
        Args:
            provider: Cloud provider ('oci', 'azure', 's3', 'aws')
        """
        provider_lower = provider.lower()
        
        if provider_lower not in CLOUD_PROVIDERS:
            raise CloudStorageError(
                f"Unsupported cloud provider: {provider}",
                provider=provider,
                operation="init",
            )
        
        self.provider = provider_lower
        self._client = None
    
    def emit(
        self,
        data: Union[List[Dict], Dict[str, List[Dict]]],
        output: str,
        config: Optional[Dict[str, Any]] = None,
        format: str = 'parquet',
        **kwargs: Any,
    ) -> str:
        """
        Upload data to cloud storage.
        
        Args:
            data: Data to upload
            output: Cloud URI (e.g., 'oci://bucket/path', 's3://bucket/path')
            config: Provider-specific configuration
            format: Data format before upload ('parquet', 'csv', 'json')
            **kwargs: Additional parameters
        
        Returns:
            str: Cloud URI of uploaded data
        
        Example:
            >>> emitter.emit(
            ...     data,
            ...     output='oci://my-bucket/data.parquet',
            ...     config={'profile': 'DEFAULT'},
            ...     format='parquet',
            ... )
        """
        # Initialize client
        self._init_client(config or {})
        
        # Parse output URI
        bucket, path = self._parse_uri(output)
        
        # Write data to temporary file
        import tempfile
        with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix=f'.{format}') as tmp:
            tmp_path = tmp.name
        
        try:
            # Write data to temp file using appropriate emitter
            self._write_temp_file(data, tmp_path, format, **kwargs)
            
            # Upload to cloud
            if self.provider == 'oci':
                return self._upload_oci(tmp_path, bucket, path)
            elif self.provider == 'azure':
                return self._upload_azure(tmp_path, bucket, path)
            elif self.provider in ('s3', 'aws'):
                return self._upload_s3(tmp_path, bucket, path)
        
        finally:
            # Clean up temp file
            Path(tmp_path).unlink(missing_ok=True)
    
    def _init_client(self, config: Dict[str, Any]) -> None:
        """Initialize cloud provider client."""
        if self.provider == 'oci':
            try:
                import oci
                oci_config = oci.config.from_file(
                    config.get('config_file', '~/.oci/config'),
                    config.get('profile', 'DEFAULT'),
                )
                self._client = oci.object_storage.ObjectStorageClient(oci_config)
                self._namespace = self._client.get_namespace().data
            except Exception as e:
                raise CloudStorageError(
                    f"Failed to initialize OCI client: {e}",
                    provider='oci',
                    operation='init',
                )
        
        elif self.provider == 'azure':
            try:
                from azure.storage.blob import BlobServiceClient
                connection_string = config.get('connection_string')
                if not connection_string:
                    raise ValueError("Azure connection_string required in config")
                self._client = BlobServiceClient.from_connection_string(connection_string)
            except Exception as e:
                raise CloudStorageError(
                    f"Failed to initialize Azure client: {e}",
                    provider='azure',
                    operation='init',
                )
        
        elif self.provider in ('s3', 'aws'):
            try:
                import boto3
                self._client = boto3.client('s3',
                    aws_access_key_id=config.get('aws_access_key_id'),
                    aws_secret_access_key=config.get('aws_secret_access_key'),
                    region_name=config.get('region', 'us-east-1'),
                )
            except Exception as e:
                raise CloudStorageError(
                    f"Failed to initialize S3 client: {e}",
                    provider='s3',
                    operation='init',
                )
    
    def _parse_uri(self, uri: str) -> tuple:
        """Parse cloud URI into bucket and path."""
        # Format: protocol://bucket/path/to/file
        parts = uri.split('://', 1)
        if len(parts) != 2:
            raise ValueError(f"Invalid cloud URI: {uri}")
        
        path_parts = parts[1].split('/', 1)
        bucket = path_parts[0]
        path = path_parts[1] if len(path_parts) > 1 else ''
        
        return bucket, path
    
    def _write_temp_file(
        self,
        data: Union[List[Dict], Dict[str, List[Dict]]],
        tmp_path: str,
        format: str,
        **kwargs: Any,
    ) -> None:
        """Write data to temporary file using appropriate emitter."""
        from ryofaker.emitters import get_emitter
        
        emitter = get_emitter(format)
        emitter.emit(data, output=tmp_path, **kwargs)
    
    def _upload_oci(self, local_path: str, bucket: str, remote_path: str) -> str:
        """Upload file to OCI Object Storage."""
        try:
            with open(local_path, 'rb') as f:
                self._client.put_object(
                    namespace_name=self._namespace,
                    bucket_name=bucket,
                    object_name=remote_path,
                    put_object_body=f,
                )
            return f"oci://{bucket}/{remote_path}"
        except Exception as e:
            raise CloudStorageError(
                f"Failed to upload to OCI: {e}",
                provider='oci',
                operation='upload',
            )
    
    def _upload_azure(self, local_path: str, container: str, blob_path: str) -> str:
        """Upload file to Azure Blob Storage."""
        try:
            blob_client = self._client.get_blob_client(container=container, blob=blob_path)
            with open(local_path, 'rb') as f:
                blob_client.upload_blob(f, overwrite=True)
            return f"azure://{container}/{blob_path}"
        except Exception as e:
            raise CloudStorageError(
                f"Failed to upload to Azure: {e}",
                provider='azure',
                operation='upload',
            )
    
    def _upload_s3(self, local_path: str, bucket: str, key: str) -> str:
        """Upload file to AWS S3."""
        try:
            self._client.upload_file(local_path, bucket, key)
            return f"s3://{bucket}/{key}"
        except Exception as e:
            raise CloudStorageError(
                f"Failed to upload to S3: {e}",
                provider='s3',
                operation='upload',
            )
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<CloudEmitter(provider={self.provider})>"
