from .start import router as start_router
from .main_menu import router as menu_router
from .admin import router as admin_router
from .booking import router as booking_router
from .calculator import router as calculator_router
from .orders import router as orders_router

all_routers = [
    start_router,
    menu_router,
    admin_router,
    booking_router,
    calculator_router,
    orders_router,
]