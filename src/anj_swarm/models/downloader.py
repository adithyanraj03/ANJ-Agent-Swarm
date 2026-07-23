import asyncio
import logging
import os
from typing import Optional
from huggingface_hub import hf_hub_download

logger = logging.getLogger(__name__)

class ModelDownloader:
    """Downloads GGUF models from HuggingFace Hub."""
    
    def __init__(self, cache_dir: str = "~/.anj_swarm/models"):
        self.cache_dir = os.path.expanduser(cache_dir)
        os.makedirs(self.cache_dir, exist_ok=True)
        
    def _download_sync(self, model_id: str, filename: str) -> str:
        """Synchronous wrapper for hf_hub_download."""
        return hf_hub_download(
            repo_id=model_id,
            filename=filename,
            cache_dir=self.cache_dir,
            local_dir=self.cache_dir,
            local_dir_use_symlinks=False
        )

    async def download(self, model_id: str, filename: str) -> Optional[str]:
        """Download a specific model file from HF Hub (async wrapper)."""
        logger.info(f"Downloading {filename} from {model_id}...")
        try:
            # Run the blocking download in a separate thread so we don't block the asyncio event loop
            local_path = await asyncio.to_thread(self._download_sync, model_id, filename)
            logger.info(f"Download complete: {local_path}")
            return local_path
        except Exception as e:
            logger.error(f"Failed to download {filename} from {model_id}: {e}")
            return None
