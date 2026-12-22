from fastapi import APIRouter
router = APIRouter(prefix="/content", tags=["content"])
@router.get('/news')
def news():
    return []
@router.get('/faq')
def faq():
    return []
@router.get('/rules')
def rules():
    return {'text': ''}
