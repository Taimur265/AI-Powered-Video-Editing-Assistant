from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from ...core.database import get_db
from ...models.user import User
from ...models.assets import AssetSuggestion, StockAsset
from ...schemas.assets import AssetSuggestionResponse, StockAssetResponse, AssetSearch, AssetSearchResult
from ..deps import get_current_user

router = APIRouter()


@router.get("/{project_id}/suggestions", response_model=List[AssetSuggestionResponse])
async def get_asset_suggestions(
    project_id: str,
    asset_type: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get B-roll and asset suggestions for a project."""
    query = select(AssetSuggestion).where(AssetSuggestion.project_id == project_id)

    if asset_type:
        query = query.where(AssetSuggestion.asset_type == asset_type)

    result = await db.execute(
        query.order_by(AssetSuggestion.timeline_position)
    )
    suggestions = result.scalars().all()

    return suggestions


@router.post("/search", response_model=AssetSearchResult)
async def search_assets(
    search: AssetSearch,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Search stock assets from various sources."""
    from ...services.asset_search import search_stock_assets

    assets, total = await search_stock_assets(
        query=search.query,
        asset_type=search.asset_type,
        page=search.page,
        page_size=search.page_size,
        source=search.source
    )

    return AssetSearchResult(
        assets=assets,
        total=total,
        page=search.page,
        page_size=search.page_size,
        query=search.query
    )


@router.put("/{project_id}/suggestions/{suggestion_id}/accept")
async def accept_asset_suggestion(
    project_id: str,
    suggestion_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Accept an asset suggestion."""
    result = await db.execute(
        select(AssetSuggestion).where(
            AssetSuggestion.id == suggestion_id,
            AssetSuggestion.project_id == project_id
        )
    )
    suggestion = result.scalar_one_or_none()

    if not suggestion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Suggestion not found"
        )

    suggestion.is_accepted = True
    await db.commit()

    return {"message": "Suggestion accepted"}


@router.post("/{project_id}/generate-suggestions")
async def generate_asset_suggestions(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate B-roll suggestions based on transcript."""
    from ...services.asset_suggestions import generate_broll_suggestions

    suggestions = await generate_broll_suggestions(project_id, db)

    return {
        "message": f"Generated {len(suggestions)} asset suggestions",
        "count": len(suggestions)
    }
