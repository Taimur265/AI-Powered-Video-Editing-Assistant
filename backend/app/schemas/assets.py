from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class AssetSearch(BaseModel):
    query: str
    asset_type: str  # broll, music, sfx, graphic
    page: int = 1
    page_size: int = 20
    source: Optional[str] = None  # pexels, pixabay, etc.


class StockAssetResponse(BaseModel):
    id: str
    asset_type: str
    source: str
    asset_url: str
    preview_url: Optional[str]
    thumbnail_url: Optional[str]
    title: Optional[str]
    description: Optional[str]
    tags: List[str]
    duration: Optional[float]
    width: Optional[int]
    height: Optional[int]
    license_type: str
    attribution_required: bool

    class Config:
        from_attributes = True


class AssetSuggestionResponse(BaseModel):
    id: str
    project_id: str
    timeline_position: float
    duration: Optional[float]
    asset_type: str
    stock_asset_id: Optional[str]
    stock_asset: Optional[StockAssetResponse]
    search_terms: List[str]
    context_text: Optional[str]
    relevance_score: float
    is_accepted: bool
    created_at: datetime

    class Config:
        from_attributes = True


class AssetSearchResult(BaseModel):
    assets: List[StockAssetResponse]
    total: int
    page: int
    page_size: int
    query: str
