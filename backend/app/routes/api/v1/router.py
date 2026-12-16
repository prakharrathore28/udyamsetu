from fastapi import APIRouter

from app.routes.health import router as health_router
from app.routes.auth import router as auth_router
from app.routes.users import router as users_router
from app.routes.businesses import router as businesses_router
from app.routes.calculators import router as calculators_router
from app.routes.schemes import router as schemes_router
from app.routes.assistant import router as assistant_router
from app.routes.business_plans import router as business_plans_router
from app.routes.financial_history import router as financial_history_router
from app.routes.support import router as support_router
from app.routes.dashboard import router as dashboard_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(businesses_router)
api_router.include_router(calculators_router)
api_router.include_router(schemes_router)
api_router.include_router(assistant_router)
api_router.include_router(business_plans_router)
api_router.include_router(financial_history_router)
api_router.include_router(support_router)
api_router.include_router(dashboard_router)
