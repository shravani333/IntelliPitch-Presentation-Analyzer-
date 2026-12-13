"""
File validation and security checks
"""
import os
import filetype
from typing import Tuple, Optional
from fastapi import UploadFile, HTTPException

class FileValidator:
    """Validate uploaded files for security and compatibility"""
    
    # Maximum file sizes (in bytes)
    MAX_PPT_SIZE = 50 * 1024 * 1024  # 50 MB
    MAX_AUDIO_SIZE = 200 * 1024 * 1024  # 200 MB
    
    # Allowed MIME types
    ALLOWED_PPT_TYPES = {
        'application/vnd.ms-powerpoint',
        'application/vnd.openxmlformats-officedocument.presentationml.presentation'
    }
    
    ALLOWED_AUDIO_TYPES = {
        'audio/mpeg',
        'audio/mp3',
        'audio/wav',
        'audio/x-wav',
        'audio/x-m4a',
        'audio/mp4'
    }
    
    @staticmethod
    async def validate_ppt_file(file: UploadFile) -> Tuple[bool, Optional[str]]:
        """
        Validate PowerPoint file
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check file extension
        if not file.filename:
            return False, "Filename is missing"
        
        if not file.filename.lower().endswith(('.ppt', '.pptx')):
            return False, "Invalid file extension. Only .ppt and .pptx files are allowed"
        
        # Read file content
        content = await file.read()
        await file.seek(0)  # Reset file pointer
        
        # Check file size
        if len(content) > FileValidator.MAX_PPT_SIZE:
            size_mb = FileValidator.MAX_PPT_SIZE / (1024 * 1024)
            return False, f"File too large. Maximum size is {size_mb}MB"
        
        # Check if file is empty
        if len(content) == 0:
            return False, "File is empty"
        
        # Validate MIME type using file content
        kind = filetype.guess(content)
        if kind is None:
            return False, "Unable to determine file type"
        
        # Check MIME type
        if kind.mime not in FileValidator.ALLOWED_PPT_TYPES:
            return False, f"Invalid file type. Expected PowerPoint file, got {kind.mime}"
        
        return True, None
    
    @staticmethod
    async def validate_audio_file(file: UploadFile) -> Tuple[bool, Optional[str]]:
        """
        Validate audio file
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check file extension
        if not file.filename:
            return False, "Filename is missing"
        
        if not file.filename.lower().endswith(('.mp3', '.wav', '.m4a')):
            return False, "Invalid file extension. Only .mp3, .wav, and .m4a files are allowed"
        
        # Read file content
        content = await file.read()
        await file.seek(0)  # Reset file pointer
        
        # Check file size
        if len(content) > FileValidator.MAX_AUDIO_SIZE:
            size_mb = FileValidator.MAX_AUDIO_SIZE / (1024 * 1024)
            return False, f"File too large. Maximum size is {size_mb}MB"
        
        # Check if file is empty
        if len(content) == 0:
            return False, "File is empty"
        
        # Validate MIME type using file content
        kind = filetype.guess(content)
        if kind is None:
            # Some audio files might not be detected, allow if extension is valid
            return True, None
        
        # Check MIME type
        if kind.mime not in FileValidator.ALLOWED_AUDIO_TYPES:
            return False, f"Invalid file type. Expected audio file, got {kind.mime}"
        
        return True, None
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitize filename to prevent path traversal attacks"""
        # Remove path separators
        filename = os.path.basename(filename)
        
        # Remove dangerous characters
        dangerous_chars = ['..', '/', '\\', '\0', '|', '>', '<', '?', '*', ':', '"']
        for char in dangerous_chars:
            filename = filename.replace(char, '_')
        
        # Limit filename length
        name, ext = os.path.splitext(filename)
        if len(name) > 100:
            name = name[:100]
        
        return name + ext