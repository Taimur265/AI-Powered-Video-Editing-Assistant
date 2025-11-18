"""
Asset Search Service

Searches for stock assets from various sources:
- Pexels
- Pixabay
- Freesound (for audio)
"""

from typing import List, Tuple, Optional
import httpx
import asyncio

from ..core.config import settings
from ..schemas.assets import StockAssetResponse


async def search_stock_assets(
    query: str,
    asset_type: str,
    page: int = 1,
    page_size: int = 20,
    source: Optional[str] = None
) -> Tuple[List[StockAssetResponse], int]:
    """Search for stock assets across multiple sources."""

    all_assets = []
    total = 0

    if asset_type in ["broll", "video"]:
        if not source or source == "pexels":
            pexels_assets, pexels_total = await search_pexels_videos(query, page, page_size)
            all_assets.extend(pexels_assets)
            total += pexels_total

        if not source or source == "pixabay":
            pixabay_assets, pixabay_total = await search_pixabay_videos(query, page, page_size)
            all_assets.extend(pixabay_assets)
            total += pixabay_total

    elif asset_type in ["music", "sfx", "audio"]:
        # Audio assets from Freesound or other sources
        pass

    elif asset_type in ["graphic", "image"]:
        if not source or source == "pexels":
            pexels_assets, pexels_total = await search_pexels_images(query, page, page_size)
            all_assets.extend(pexels_assets)
            total += pexels_total

    return all_assets, total


async def search_pexels_videos(
    query: str,
    page: int = 1,
    page_size: int = 20
) -> Tuple[List[StockAssetResponse], int]:
    """Search Pexels for videos."""

    if not settings.PEXELS_API_KEY:
        return [], 0

    url = "https://api.pexels.com/videos/search"
    headers = {"Authorization": settings.PEXELS_API_KEY}
    params = {
        "query": query,
        "page": page,
        "per_page": page_size
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

        assets = []
        for video in data.get("videos", []):
            # Get best quality video file
            video_files = video.get("video_files", [])
            best_file = max(video_files, key=lambda f: f.get("width", 0), default={})

            asset = StockAssetResponse(
                id=f"pexels_video_{video['id']}",
                asset_type="broll",
                source="pexels",
                asset_url=best_file.get("link", ""),
                preview_url=video.get("video_pictures", [{}])[0].get("picture", ""),
                thumbnail_url=video.get("image", ""),
                title=video.get("url", "").split("/")[-1].replace("-", " "),
                description="",
                tags=[],
                duration=video.get("duration"),
                width=best_file.get("width"),
                height=best_file.get("height"),
                license_type="free",
                attribution_required=False
            )
            assets.append(asset)

        return assets, data.get("total_results", 0)

    except Exception as e:
        return [], 0


async def search_pexels_images(
    query: str,
    page: int = 1,
    page_size: int = 20
) -> Tuple[List[StockAssetResponse], int]:
    """Search Pexels for images."""

    if not settings.PEXELS_API_KEY:
        return [], 0

    url = "https://api.pexels.com/v1/search"
    headers = {"Authorization": settings.PEXELS_API_KEY}
    params = {
        "query": query,
        "page": page,
        "per_page": page_size
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

        assets = []
        for photo in data.get("photos", []):
            asset = StockAssetResponse(
                id=f"pexels_image_{photo['id']}",
                asset_type="graphic",
                source="pexels",
                asset_url=photo.get("src", {}).get("original", ""),
                preview_url=photo.get("src", {}).get("medium", ""),
                thumbnail_url=photo.get("src", {}).get("tiny", ""),
                title=photo.get("alt", ""),
                description=photo.get("alt", ""),
                tags=[],
                duration=None,
                width=photo.get("width"),
                height=photo.get("height"),
                license_type="free",
                attribution_required=False
            )
            assets.append(asset)

        return assets, data.get("total_results", 0)

    except Exception as e:
        return [], 0


async def search_pixabay_videos(
    query: str,
    page: int = 1,
    page_size: int = 20
) -> Tuple[List[StockAssetResponse], int]:
    """Search Pixabay for videos."""

    if not settings.PIXABAY_API_KEY:
        return [], 0

    url = "https://pixabay.com/api/videos/"
    params = {
        "key": settings.PIXABAY_API_KEY,
        "q": query,
        "page": page,
        "per_page": page_size
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

        assets = []
        for video in data.get("hits", []):
            videos = video.get("videos", {})
            best_video = videos.get("large", videos.get("medium", videos.get("small", {})))

            asset = StockAssetResponse(
                id=f"pixabay_video_{video['id']}",
                asset_type="broll",
                source="pixabay",
                asset_url=best_video.get("url", ""),
                preview_url=video.get("picture_id", ""),
                thumbnail_url=f"https://i.vimeocdn.com/video/{video.get('picture_id')}_295x166.jpg",
                title=video.get("tags", ""),
                description="",
                tags=video.get("tags", "").split(", "),
                duration=video.get("duration"),
                width=best_video.get("width"),
                height=best_video.get("height"),
                license_type="free",
                attribution_required=False
            )
            assets.append(asset)

        return assets, data.get("total", 0)

    except Exception as e:
        return [], 0
