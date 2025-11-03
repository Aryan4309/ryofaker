"""
Unit tests for CloudEmitter with 100% coverage.
"""

import tempfile
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch, mock_open
import pytest
import sys

from ryofaker.emitters.cloud_emitter import CloudEmitter
from ryofaker.exceptions import CloudStorageError


class TestCloudEmitterInit:
    """Test CloudEmitter initialization."""

    def test_init_with_valid_oci_provider(self):
        """Test initialization with OCI provider."""
        emitter = CloudEmitter(provider='oci')
        assert emitter.provider == 'oci'
        assert emitter._client is None

    def test_init_with_valid_azure_provider(self):
        """Test initialization with Azure provider."""
        emitter = CloudEmitter(provider='azure')
        assert emitter.provider == 'azure'
        assert emitter._client is None

    def test_init_with_valid_aws_provider(self):
        """Test initialization with AWS provider."""
        emitter = CloudEmitter(provider='aws')
        assert emitter.provider == 'aws'
        assert emitter._client is None

    def test_init_with_uppercase_provider(self):
        """Test initialization with uppercase provider name."""
        emitter = CloudEmitter(provider='OCI')
        assert emitter.provider == 'oci'

    def test_init_with_mixed_case_provider(self):
        """Test initialization with mixed case provider name."""
        emitter = CloudEmitter(provider='AzUrE')
        assert emitter.provider == 'azure'

    def test_init_with_invalid_provider(self):
        """Test initialization with invalid provider raises error."""
        with pytest.raises(CloudStorageError) as exc_info:
            CloudEmitter(provider='invalid')
        
        assert "Unsupported cloud provider: invalid" in str(exc_info.value)
        assert exc_info.value.provider == 'invalid'
        assert exc_info.value.operation == 'init'

    def test_init_with_invalid_s3_provider(self):
        """Test that 's3' provider is not supported (only 'aws')."""
        with pytest.raises(CloudStorageError) as exc_info:
            CloudEmitter(provider='s3')
        
        assert "Unsupported cloud provider: s3" in str(exc_info.value)

    @patch('ryofaker.config.DEFAULT_CLOUD_PROVIDER', 'oci')
    def test_init_with_default_provider(self):
        """Test initialization with default provider."""
        emitter = CloudEmitter()
        assert emitter.provider == 'oci'


class TestCloudEmitterRepr:
    """Test CloudEmitter string representation."""

    def test_repr(self):
        """Test __repr__ method."""
        emitter = CloudEmitter(provider='oci')
        assert repr(emitter) == "<CloudEmitter(provider=oci)>"

    def test_repr_azure(self):
        """Test __repr__ method for Azure."""
        emitter = CloudEmitter(provider='azure')
        assert repr(emitter) == "<CloudEmitter(provider=azure)>"


class TestCloudEmitterParseUri:
    """Test URI parsing."""

    def test_parse_uri_with_path(self):
        """Test parsing URI with bucket and path."""
        emitter = CloudEmitter(provider='oci')
        bucket, path = emitter._parse_uri('oci://my-bucket/path/to/file.parquet')
        assert bucket == 'my-bucket'
        assert path == 'path/to/file.parquet'

    def test_parse_uri_without_path(self):
        """Test parsing URI with bucket only (tests else branch: len(path_parts) <= 1)."""
        emitter = CloudEmitter(provider='oci')
        bucket, path = emitter._parse_uri('oci://my-bucket')
        assert bucket == 'my-bucket'
        assert path == ''  # This triggers the 'else' branch in the code

    def test_parse_uri_with_nested_path(self):
        """Test parsing URI with nested path."""
        emitter = CloudEmitter(provider='aws')
        bucket, path = emitter._parse_uri('s3://bucket/a/b/c/file.csv')
        assert bucket == 'bucket'
        assert path == 'a/b/c/file.csv'

    def test_parse_uri_invalid_format(self):
        """Test parsing invalid URI raises error."""
        emitter = CloudEmitter(provider='oci')
        with pytest.raises(ValueError) as exc_info:
            emitter._parse_uri('invalid-uri')
        assert "Invalid cloud URI: invalid-uri" in str(exc_info.value)

    def test_parse_uri_missing_protocol(self):
        """Test parsing URI without protocol."""
        emitter = CloudEmitter(provider='oci')
        with pytest.raises(ValueError) as exc_info:
            emitter._parse_uri('bucket/path/file.txt')
        assert "Invalid cloud URI" in str(exc_info.value)
    
    def test_parse_uri_with_trailing_slash(self):
        """Test parsing URI with trailing slash after bucket."""
        emitter = CloudEmitter(provider='oci')
        bucket, path = emitter._parse_uri('oci://my-bucket/')
        assert bucket == 'my-bucket'
        # After split, path_parts will be ['my-bucket', '']
        # len(path_parts) > 1 is True, so path = ''
        assert path == ''


class TestCloudEmitterInitClient:
    """Test client initialization for different providers."""

    def test_init_oci_client_default_config(self):
        """Test OCI client initialization with default config."""
        # Mock the oci module before it gets imported
        mock_oci = MagicMock()
        mock_config = {'config': 'data'}
        mock_oci.config.from_file.return_value = mock_config
        
        mock_client = Mock()
        mock_client.get_namespace.return_value.data = 'test-namespace'
        mock_oci.object_storage.ObjectStorageClient.return_value = mock_client
        
        with patch.dict('sys.modules', {'oci': mock_oci, 'oci.config': mock_oci.config, 
                                        'oci.object_storage': mock_oci.object_storage}):
            emitter = CloudEmitter(provider='oci')
            emitter._init_client({})

            mock_oci.config.from_file.assert_called_once_with('~/.oci/config', 'DEFAULT')
            mock_oci.object_storage.ObjectStorageClient.assert_called_once_with(mock_config)
            assert emitter._client == mock_client
            assert emitter._namespace == 'test-namespace'

    def test_init_oci_client_custom_config(self):
        """Test OCI client initialization with custom config."""
        mock_oci = MagicMock()
        mock_config = {'config': 'data'}
        mock_oci.config.from_file.return_value = mock_config
        
        mock_client = Mock()
        mock_client.get_namespace.return_value.data = 'custom-namespace'
        mock_oci.object_storage.ObjectStorageClient.return_value = mock_client
        
        with patch.dict('sys.modules', {'oci': mock_oci, 'oci.config': mock_oci.config,
                                        'oci.object_storage': mock_oci.object_storage}):
            emitter = CloudEmitter(provider='oci')
            config = {
                'config_file': '/custom/path/config',
                'profile': 'CUSTOM_PROFILE'
            }
            emitter._init_client(config)

            mock_oci.config.from_file.assert_called_once_with('/custom/path/config', 'CUSTOM_PROFILE')
            assert emitter._namespace == 'custom-namespace'

    def test_init_oci_client_failure(self):
        """Test OCI client initialization failure."""
        mock_oci = MagicMock()
        mock_oci.config.from_file.side_effect = Exception("OCI config error")
        
        with patch.dict('sys.modules', {'oci': mock_oci, 'oci.config': mock_oci.config,
                                        'oci.object_storage': mock_oci.object_storage}):
            emitter = CloudEmitter(provider='oci')
            with pytest.raises(CloudStorageError) as exc_info:
                emitter._init_client({})

            assert "Failed to initialize OCI client" in str(exc_info.value)
            assert exc_info.value.provider == 'oci'
            assert exc_info.value.operation == 'init'

    def test_init_azure_client_success(self):
        """Test Azure client initialization success."""
        mock_azure = MagicMock()
        mock_client = Mock()
        mock_azure.storage.blob.BlobServiceClient.from_connection_string.return_value = mock_client
        
        with patch.dict('sys.modules', {'azure': mock_azure, 'azure.storage': mock_azure.storage,
                                        'azure.storage.blob': mock_azure.storage.blob}):
            emitter = CloudEmitter(provider='azure')
            config = {'connection_string': 'DefaultEndpointsProtocol=https;...'}
            emitter._init_client(config)

            mock_azure.storage.blob.BlobServiceClient.from_connection_string.assert_called_once_with(
                'DefaultEndpointsProtocol=https;...'
            )
            assert emitter._client == mock_client

    def test_init_azure_client_missing_connection_string(self):
        """Test Azure client initialization without connection string."""
        mock_azure = MagicMock()
        
        with patch.dict('sys.modules', {'azure': mock_azure, 'azure.storage': mock_azure.storage,
                                        'azure.storage.blob': mock_azure.storage.blob}):
            emitter = CloudEmitter(provider='azure')
            with pytest.raises(CloudStorageError) as exc_info:
                emitter._init_client({})

            assert "Failed to initialize Azure client" in str(exc_info.value)
            assert exc_info.value.provider == 'azure'
            assert exc_info.value.operation == 'init'

    def test_init_azure_client_failure(self):
        """Test Azure client initialization failure."""
        mock_azure = MagicMock()
        mock_azure.storage.blob.BlobServiceClient.from_connection_string.side_effect = Exception("Azure connection error")
        
        with patch.dict('sys.modules', {'azure': mock_azure, 'azure.storage': mock_azure.storage,
                                        'azure.storage.blob': mock_azure.storage.blob}):
            emitter = CloudEmitter(provider='azure')
            config = {'connection_string': 'invalid'}
            with pytest.raises(CloudStorageError) as exc_info:
                emitter._init_client(config)

            assert "Failed to initialize Azure client" in str(exc_info.value)
            assert exc_info.value.provider == 'azure'

    def test_init_s3_client_default_config(self):
        """Test S3 client initialization with default config."""
        mock_boto3 = MagicMock()
        mock_client = Mock()
        mock_boto3.client.return_value = mock_client
        
        with patch.dict('sys.modules', {'boto3': mock_boto3}):
            emitter = CloudEmitter(provider='aws')
            emitter._init_client({})

            mock_boto3.client.assert_called_once_with(
                's3',
                aws_access_key_id=None,
                aws_secret_access_key=None,
                region_name='us-east-1'
            )
            assert emitter._client == mock_client

    def test_init_s3_client_custom_config(self):
        """Test S3 client initialization with custom config."""
        mock_boto3 = MagicMock()
        mock_client = Mock()
        mock_boto3.client.return_value = mock_client
        
        with patch.dict('sys.modules', {'boto3': mock_boto3}):
            emitter = CloudEmitter(provider='aws')
            config = {
                'aws_access_key_id': 'AKIAIOSFODNN7EXAMPLE',
                'aws_secret_access_key': 'wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY',
                'region': 'eu-west-1'
            }
            emitter._init_client(config)

            mock_boto3.client.assert_called_once_with(
                's3',
                aws_access_key_id='AKIAIOSFODNN7EXAMPLE',
                aws_secret_access_key='wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY',
                region_name='eu-west-1'
            )

    def test_init_s3_client_failure(self):
        """Test S3 client initialization failure."""
        mock_boto3 = MagicMock()
        mock_boto3.client.side_effect = Exception("S3 connection error")
        
        with patch.dict('sys.modules', {'boto3': mock_boto3}):
            emitter = CloudEmitter(provider='aws')
            with pytest.raises(CloudStorageError) as exc_info:
                emitter._init_client({})

            assert "Failed to initialize S3 client" in str(exc_info.value)
            assert exc_info.value.provider == 's3'
            assert exc_info.value.operation == 'init'


class TestCloudEmitterWriteTempFile:
    """Test temporary file writing."""

    @patch('ryofaker.emitters.get_emitter')
    def test_write_temp_file_parquet(self, mock_get_emitter):
        """Test writing parquet temp file."""
        mock_emitter = Mock()
        mock_get_emitter.return_value = mock_emitter

        emitter = CloudEmitter(provider='oci')
        data = [{'id': 1, 'name': 'test'}]
        emitter._write_temp_file(data, '/tmp/test.parquet', 'parquet')

        mock_get_emitter.assert_called_once_with('parquet')
        mock_emitter.emit.assert_called_once_with(data, output='/tmp/test.parquet')

    @patch('ryofaker.emitters.get_emitter')
    def test_write_temp_file_csv(self, mock_get_emitter):
        """Test writing CSV temp file."""
        mock_emitter = Mock()
        mock_get_emitter.return_value = mock_emitter

        emitter = CloudEmitter(provider='aws')
        data = [{'id': 1}, {'id': 2}]
        emitter._write_temp_file(data, '/tmp/test.csv', 'csv', delimiter=';')

        mock_get_emitter.assert_called_once_with('csv')
        mock_emitter.emit.assert_called_once_with(
            data, 
            output='/tmp/test.csv', 
            delimiter=';'
        )

    @patch('ryofaker.emitters.get_emitter')
    def test_write_temp_file_json(self, mock_get_emitter):
        """Test writing JSON temp file."""
        mock_emitter = Mock()
        mock_get_emitter.return_value = mock_emitter

        emitter = CloudEmitter(provider='azure')
        data = {'table1': [{'id': 1}]}
        emitter._write_temp_file(data, '/tmp/test.json', 'json', indent=2)

        mock_get_emitter.assert_called_once_with('json')
        mock_emitter.emit.assert_called_once_with(
            data, 
            output='/tmp/test.json', 
            indent=2
        )


class TestCloudEmitterUploadOCI:
    """Test OCI upload functionality."""

    def test_upload_oci_success(self):
        """Test successful OCI upload."""
        emitter = CloudEmitter(provider='oci')
        mock_client = Mock()
        emitter._client = mock_client
        emitter._namespace = 'test-namespace'

        with patch('builtins.open', mock_open(read_data=b'test data')):
            result = emitter._upload_oci('/tmp/test.parquet', 'my-bucket', 'path/to/file.parquet')

        assert result == 'oci://my-bucket/path/to/file.parquet'
        mock_client.put_object.assert_called_once()
        call_args = mock_client.put_object.call_args[1]
        assert call_args['namespace_name'] == 'test-namespace'
        assert call_args['bucket_name'] == 'my-bucket'
        assert call_args['object_name'] == 'path/to/file.parquet'

    def test_upload_oci_failure(self):
        """Test OCI upload failure."""
        emitter = CloudEmitter(provider='oci')
        mock_client = Mock()
        mock_client.put_object.side_effect = Exception("Upload failed")
        emitter._client = mock_client
        emitter._namespace = 'test-namespace'

        with patch('builtins.open', mock_open(read_data=b'test data')):
            with pytest.raises(CloudStorageError) as exc_info:
                emitter._upload_oci('/tmp/test.parquet', 'my-bucket', 'path/file.parquet')

        assert "Failed to upload to OCI" in str(exc_info.value)
        assert exc_info.value.provider == 'oci'
        assert exc_info.value.operation == 'upload'


class TestCloudEmitterUploadAzure:
    """Test Azure upload functionality."""

    def test_upload_azure_success(self):
        """Test successful Azure upload."""
        emitter = CloudEmitter(provider='azure')
        mock_client = Mock()
        mock_blob_client = Mock()
        mock_client.get_blob_client.return_value = mock_blob_client
        emitter._client = mock_client

        with patch('builtins.open', mock_open(read_data=b'test data')):
            result = emitter._upload_azure('/tmp/test.csv', 'container', 'path/file.csv')

        assert result == 'azure://container/path/file.csv'
        mock_client.get_blob_client.assert_called_once_with(
            container='container', 
            blob='path/file.csv'
        )
        mock_blob_client.upload_blob.assert_called_once()
        assert mock_blob_client.upload_blob.call_args[1]['overwrite'] is True

    def test_upload_azure_failure(self):
        """Test Azure upload failure."""
        emitter = CloudEmitter(provider='azure')
        mock_client = Mock()
        mock_client.get_blob_client.side_effect = Exception("Blob upload failed")
        emitter._client = mock_client

        with patch('builtins.open', mock_open(read_data=b'test data')):
            with pytest.raises(CloudStorageError) as exc_info:
                emitter._upload_azure('/tmp/test.csv', 'container', 'file.csv')

        assert "Failed to upload to Azure" in str(exc_info.value)
        assert exc_info.value.provider == 'azure'
        assert exc_info.value.operation == 'upload'


class TestCloudEmitterUploadS3:
    """Test S3 upload functionality."""

    def test_upload_s3_success(self):
        """Test successful S3 upload."""
        emitter = CloudEmitter(provider='aws')
        mock_client = Mock()
        emitter._client = mock_client

        result = emitter._upload_s3('/tmp/test.json', 'my-bucket', 'path/to/file.json')

        assert result == 's3://my-bucket/path/to/file.json'
        mock_client.upload_file.assert_called_once_with(
            '/tmp/test.json', 
            'my-bucket', 
            'path/to/file.json'
        )

    def test_upload_s3_failure(self):
        """Test S3 upload failure."""
        emitter = CloudEmitter(provider='aws')
        mock_client = Mock()
        mock_client.upload_file.side_effect = Exception("S3 upload error")
        emitter._client = mock_client

        with pytest.raises(CloudStorageError) as exc_info:
            emitter._upload_s3('/tmp/test.json', 'bucket', 'file.json')

        assert "Failed to upload to S3" in str(exc_info.value)
        assert exc_info.value.provider == 's3'
        assert exc_info.value.operation == 'upload'


class TestCloudEmitterEmit:
    """Test main emit functionality."""

    @patch.object(CloudEmitter, '_upload_oci')
    @patch.object(CloudEmitter, '_write_temp_file')
    @patch.object(CloudEmitter, '_init_client')
    @patch('tempfile.NamedTemporaryFile')
    @patch('pathlib.Path.unlink')
    def test_emit_oci_success(self, mock_unlink, mock_tempfile, mock_init, 
                              mock_write, mock_upload):
        """Test successful emit to OCI."""
        mock_temp = MagicMock()
        mock_temp.name = '/tmp/test123.parquet'
        mock_tempfile.return_value.__enter__.return_value = mock_temp
        mock_upload.return_value = 'oci://bucket/path/file.parquet'

        emitter = CloudEmitter(provider='oci')
        data = [{'id': 1, 'name': 'test'}]
        config = {'profile': 'DEFAULT'}
        
        result = emitter.emit(
            data, 
            output='oci://bucket/path/file.parquet',
            config=config,
            format='parquet'
        )

        assert result == 'oci://bucket/path/file.parquet'
        mock_init.assert_called_once_with(config)
        mock_write.assert_called_once_with(data, '/tmp/test123.parquet', 'parquet')
        mock_upload.assert_called_once_with('/tmp/test123.parquet', 'bucket', 'path/file.parquet')
        mock_unlink.assert_called_once_with(missing_ok=True)

    @patch.object(CloudEmitter, '_upload_azure')
    @patch.object(CloudEmitter, '_write_temp_file')
    @patch.object(CloudEmitter, '_init_client')
    @patch('tempfile.NamedTemporaryFile')
    @patch('pathlib.Path.unlink')
    def test_emit_azure_success(self, mock_unlink, mock_tempfile, mock_init,
                                 mock_write, mock_upload):
        """Test successful emit to Azure."""
        mock_temp = MagicMock()
        mock_temp.name = '/tmp/test456.csv'
        mock_tempfile.return_value.__enter__.return_value = mock_temp
        mock_upload.return_value = 'azure://container/file.csv'

        emitter = CloudEmitter(provider='azure')
        data = [{'id': 1}]
        config = {'connection_string': 'test'}
        
        result = emitter.emit(
            data,
            output='azure://container/file.csv',
            config=config,
            format='csv'
        )

        assert result == 'azure://container/file.csv'
        mock_init.assert_called_once_with(config)
        mock_write.assert_called_once_with(data, '/tmp/test456.csv', 'csv')
        mock_upload.assert_called_once_with('/tmp/test456.csv', 'container', 'file.csv')

    @patch.object(CloudEmitter, '_upload_s3')
    @patch.object(CloudEmitter, '_write_temp_file')
    @patch.object(CloudEmitter, '_init_client')
    @patch('tempfile.NamedTemporaryFile')
    @patch('pathlib.Path.unlink')
    def test_emit_s3_success(self, mock_unlink, mock_tempfile, mock_init,
                             mock_write, mock_upload):
        """Test successful emit to S3 using 'aws' provider."""
        mock_temp = MagicMock()
        mock_temp.name = '/tmp/test789.json'
        mock_tempfile.return_value.__enter__.return_value = mock_temp
        mock_upload.return_value = 's3://bucket/file.json'

        emitter = CloudEmitter(provider='aws')
        data = {'table': [{'id': 1}]}
        
        result = emitter.emit(
            data,
            output='s3://bucket/file.json',
            format='json'
        )

        assert result == 's3://bucket/file.json'
        mock_init.assert_called_once_with({})
        mock_write.assert_called_once_with(data, '/tmp/test789.json', 'json')
        mock_upload.assert_called_once_with('/tmp/test789.json', 'bucket', 'file.json')

    @patch.object(CloudEmitter, '_upload_s3')
    @patch.object(CloudEmitter, '_write_temp_file')
    @patch.object(CloudEmitter, '_init_client')
    @patch('tempfile.NamedTemporaryFile')
    @patch('pathlib.Path.unlink')
    def test_emit_aws_provider(self, mock_unlink, mock_tempfile, mock_init,
                                mock_write, mock_upload):
        """Test emit with 'aws' provider alias for S3."""
        mock_temp = MagicMock()
        mock_temp.name = '/tmp/test.parquet'
        mock_tempfile.return_value.__enter__.return_value = mock_temp
        mock_upload.return_value = 's3://bucket/file.parquet'

        emitter = CloudEmitter(provider='aws')
        data = [{'id': 1}]
        
        result = emitter.emit(data, output='s3://bucket/file.parquet')

        assert result == 's3://bucket/file.parquet'
        mock_upload.assert_called_once()

    @patch.object(CloudEmitter, '_write_temp_file')
    @patch.object(CloudEmitter, '_init_client')
    @patch('tempfile.NamedTemporaryFile')
    @patch('pathlib.Path.unlink')
    def test_emit_cleanup_on_error(self, mock_unlink, mock_tempfile, 
                                    mock_init, mock_write):
        """Test temp file cleanup on error."""
        mock_temp = MagicMock()
        mock_temp.name = '/tmp/error_test.parquet'
        mock_tempfile.return_value.__enter__.return_value = mock_temp
        mock_write.side_effect = Exception("Write failed")

        emitter = CloudEmitter(provider='oci')
        data = [{'id': 1}]
        
        with pytest.raises(Exception):
            emitter.emit(data, output='oci://bucket/file.parquet')

        # Ensure cleanup happened
        mock_unlink.assert_called_once_with(missing_ok=True)

    @patch.object(CloudEmitter, '_upload_oci')
    @patch.object(CloudEmitter, '_write_temp_file')
    @patch.object(CloudEmitter, '_init_client')
    @patch('tempfile.NamedTemporaryFile')
    @patch('pathlib.Path.unlink')
    def test_emit_with_kwargs(self, mock_unlink, mock_tempfile, mock_init,
                              mock_write, mock_upload):
        """Test emit with additional kwargs passed to write."""
        mock_temp = MagicMock()
        mock_temp.name = '/tmp/kwargs_test.csv'
        mock_tempfile.return_value.__enter__.return_value = mock_temp
        mock_upload.return_value = 'oci://bucket/file.csv'

        emitter = CloudEmitter(provider='oci')
        data = [{'id': 1}]
        
        result = emitter.emit(
            data,
            output='oci://bucket/file.csv',
            format='csv',
            delimiter=';',
            encoding='utf-8'
        )

        mock_write.assert_called_once_with(
            data, 
            '/tmp/kwargs_test.csv', 
            'csv',
            delimiter=';',
            encoding='utf-8'
        )

    @patch.object(CloudEmitter, '_upload_oci')
    @patch.object(CloudEmitter, '_write_temp_file')
    @patch.object(CloudEmitter, '_init_client')
    @patch('tempfile.NamedTemporaryFile')
    @patch('pathlib.Path.unlink')
    def test_emit_default_format(self, mock_unlink, mock_tempfile, mock_init,
                                  mock_write, mock_upload):
        """Test emit with default parquet format."""
        mock_temp = MagicMock()
        mock_temp.name = '/tmp/default.parquet'
        mock_tempfile.return_value.__enter__.return_value = mock_temp
        mock_upload.return_value = 'oci://bucket/file.parquet'

        emitter = CloudEmitter(provider='oci')
        data = [{'id': 1}]
        
        result = emitter.emit(data, output='oci://bucket/file.parquet')

        # Check that parquet format was used by default
        mock_tempfile.assert_called_once()
        call_kwargs = mock_tempfile.call_args[1]
        assert call_kwargs['suffix'] == '.parquet'

    @patch.object(CloudEmitter, '_upload_s3')
    @patch.object(CloudEmitter, '_write_temp_file')
    @patch.object(CloudEmitter, '_init_client')
    @patch('tempfile.NamedTemporaryFile')
    @patch('pathlib.Path.unlink')
    def test_emit_s3_with_aws_in_code(self, mock_unlink, mock_tempfile, mock_init,
                                       mock_write, mock_upload):
        """Test that 'aws' provider triggers S3 upload in emit."""
        mock_temp = MagicMock()
        mock_temp.name = '/tmp/aws_test.json'
        mock_tempfile.return_value.__enter__.return_value = mock_temp
        mock_upload.return_value = 's3://bucket/file.json'

        emitter = CloudEmitter(provider='aws')
        # Verify that provider 'aws' correctly maps to _upload_s3 in emit
        assert emitter.provider == 'aws'
        
        data = [{'id': 1}]
        result = emitter.emit(data, output='s3://bucket/file.json')
        
        # The emit method should call _upload_s3 for 'aws' provider
        assert result == 's3://bucket/file.json'
        mock_upload.assert_called_once()


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--cov=ryofaker.emitters.cloud_emitter', 
                 '--cov-report=term-missing', '--cov-report=html'])