"""Thinkific API Client

Ce client HTTP async communique avec l'API Thinkific pour synchroniser
les utilisateurs, cours, inscriptions, produits, et commandes.
"""

import httpx
from typing import Any, Dict, List, Optional

from ...config import settings
from .constants import THINKIFIC_BASE_URL


class ThinkificClient:
    """Client HTTP async pour l'API Thinkific"""

    def __init__(self):
        self.base_url = THINKIFIC_BASE_URL
        self.api_key = settings.THINKIFIC_API_KEY.get_secret_value()
        self.subdomain = settings.THINKIFIC_SUBDOMAIN

    def _get_headers(self) -> Dict[str, str]:
        """Get authentication headers for Thinkific API"""
        return {
            "X-Auth-API-Key": self.api_key,
            "X-Auth-Subdomain": self.subdomain,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    # ========== USERS ==========

    async def get_users(
        self,
        page: int = 1,
        limit: int = 25,
        email: Optional[str] = None,
        role: Optional[str] = None,
        external_source: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        List users with optional filters

        Args:
            page: Page number (default: 1)
            limit: Items per page (default: 25, max: 100)
            email: Filter by email
            role: Filter by role (student, admin, affiliate)
            external_source: Filter by external source
        """
        params = {"page": page, "limit": limit}

        if email:
            params["query[email]"] = email
        if role:
            params["query[role]"] = role
        if external_source:
            params["query[external_source]"] = external_source

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/users", headers=self._get_headers(), params=params, timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    async def get_user(self, user_id: int) -> Dict[str, Any]:
        """Get a specific user by ID"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/users/{user_id}", headers=self._get_headers(), timeout=30.0)
            response.raise_for_status()
            return response.json()

    async def create_user(
        self,
        email: str,
        first_name: str,
        last_name: str,
        password: Optional[str] = None,
        roles: Optional[List[str]] = None,
        send_welcome_email: bool = False,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Create a new user in Thinkific

        Args:
            email: User email (required)
            first_name: User first name (required)
            last_name: User last name (required)
            password: User password (optional)
            roles: List of roles (optional)
            send_welcome_email: Send welcome email (default: False)
            **kwargs: Additional optional fields (company, bio, etc.)
        """
        payload = {
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
            "send_welcome_email": send_welcome_email,
        }

        if password:
            payload["password"] = password
        if roles:
            payload["roles"] = roles

        # Add optional fields
        payload.update(kwargs)

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/users", headers=self._get_headers(), json=payload, timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    async def update_user(self, user_id: int, **kwargs) -> Dict[str, Any]:
        """Update a user"""
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.base_url}/users/{user_id}", headers=self._get_headers(), json=kwargs, timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    # ========== COURSES ==========

    async def get_courses(self, page: int = 1, limit: int = 25) -> Dict[str, Any]:
        """List all courses"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/courses",
                headers=self._get_headers(),
                params={"page": page, "limit": limit},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_course(self, course_id: int) -> Dict[str, Any]:
        """Get a specific course"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/courses/{course_id}", headers=self._get_headers(), timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    async def get_course_chapters(self, course_id: int, page: int = 1, limit: int = 25) -> Dict[str, Any]:
        """Get chapters for a course"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/courses/{course_id}/chapters",
                headers=self._get_headers(),
                params={"page": page, "limit": limit},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_chapter(self, chapter_id: int) -> Dict[str, Any]:
        """Get a specific chapter"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/chapters/{chapter_id}", headers=self._get_headers(), timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    async def get_content(self, content_id: int) -> Dict[str, Any]:
        """Get a specific content (lesson, quiz, etc.)"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/contents/{content_id}", headers=self._get_headers(), timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    # ========== ENROLLMENTS ==========

    async def get_enrollments(
        self,
        page: int = 1,
        limit: int = 25,
        user_id: Optional[int] = None,
        course_id: Optional[int] = None,
        email: Optional[str] = None,
        completed: Optional[bool] = None,
        expired: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        List enrollments with filters

        Args:
            page: Page number
            limit: Items per page
            user_id: Filter by user ID
            course_id: Filter by course ID
            email: Filter by user email
            completed: Filter by completion status
            expired: Filter by expiry status
        """
        params = {"page": page, "limit": limit}

        if user_id:
            params["query[user_id]"] = user_id
        if course_id:
            params["query[course_id]"] = course_id
        if email:
            params["query[email]"] = email
        if completed is not None:
            params["query[completed]"] = str(completed).lower()
        if expired is not None:
            params["query[expired]"] = str(expired).lower()

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/enrollments", headers=self._get_headers(), params=params, timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    async def get_enrollment(self, enrollment_id: int) -> Dict[str, Any]:
        """Get a specific enrollment"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/enrollments/{enrollment_id}", headers=self._get_headers(), timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    async def create_enrollment(
        self, course_id: int, user_id: int, activated_at: Optional[str] = None, expiry_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a new enrollment

        Args:
            course_id: Course ID (required)
            user_id: User ID (required)
            activated_at: Activation date (ISO format, optional)
            expiry_date: Expiry date (ISO format, optional)
        """
        payload = {"course_id": course_id, "user_id": user_id}

        if activated_at:
            payload["activated_at"] = activated_at
        if expiry_date:
            payload["expiry_date"] = expiry_date

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/enrollments", headers=self._get_headers(), json=payload, timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    async def update_enrollment(self, enrollment_id: int, **kwargs) -> Dict[str, Any]:
        """Update an enrollment (e.g., expiry_date, activated_at)"""
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.base_url}/enrollments/{enrollment_id}", headers=self._get_headers(), json=kwargs, timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    # ========== PRODUCTS ==========

    async def get_products(self, page: int = 1, limit: int = 25) -> Dict[str, Any]:
        """List all products"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/products",
                headers=self._get_headers(),
                params={"page": page, "limit": limit},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_product(self, product_id: int) -> Dict[str, Any]:
        """Get a specific product"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/products/{product_id}", headers=self._get_headers(), timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    # ========== ORDERS ==========

    async def get_orders(self, page: int = 1, limit: int = 25) -> Dict[str, Any]:
        """List all orders"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/orders",
                headers=self._get_headers(),
                params={"page": page, "limit": limit},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_order(self, order_id: int) -> Dict[str, Any]:
        """Get a specific order"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/orders/{order_id}", headers=self._get_headers(), timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    # ========== INSTRUCTORS ==========

    async def get_instructors(self, page: int = 1, limit: int = 25) -> Dict[str, Any]:
        """List all instructors"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/instructors",
                headers=self._get_headers(),
                params={"page": page, "limit": limit},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_instructor(self, instructor_id: int) -> Dict[str, Any]:
        """Get a specific instructor"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/instructor/{instructor_id}", headers=self._get_headers(), timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    async def create_instructor(
        self, first_name: str, last_name: str, email: Optional[str] = None, **kwargs
    ) -> Dict[str, Any]:
        """Create a new instructor"""
        payload = {"first_name": first_name, "last_name": last_name}

        if email:
            payload["email"] = email

        payload.update(kwargs)

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/instructors", headers=self._get_headers(), json=payload, timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    async def update_instructor(self, instructor_id: int, **kwargs) -> Dict[str, Any]:
        """Update an instructor"""
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.base_url}/instructor/{instructor_id}", headers=self._get_headers(), json=kwargs, timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    # ========== BUNDLES ==========

    async def get_bundles(self, page: int = 1, limit: int = 25) -> Dict[str, Any]:
        """List all bundles"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/bundles",
                headers=self._get_headers(),
                params={"page": page, "limit": limit},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_bundle(self, bundle_id: int) -> Dict[str, Any]:
        """Get a specific bundle"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/bundles/{bundle_id}", headers=self._get_headers(), timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    # ========== COUPONS ==========

    async def get_coupons(self, page: int = 1, limit: int = 25) -> Dict[str, Any]:
        """List all coupons"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/coupons",
                headers=self._get_headers(),
                params={"page": page, "limit": limit},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_coupon(self, coupon_id: int) -> Dict[str, Any]:
        """Get a specific coupon"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/coupons/{coupon_id}", headers=self._get_headers(), timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    # ========== PROMOTIONS ==========

    async def get_promotions(self, page: int = 1, limit: int = 25) -> Dict[str, Any]:
        """List all promotions"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/promotions",
                headers=self._get_headers(),
                params={"page": page, "limit": limit},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_promotion(self, promotion_id: int) -> Dict[str, Any]:
        """Get a specific promotion"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/promotions/{promotion_id}", headers=self._get_headers(), timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    # ========== COURSE REVIEWS ==========

    async def get_course_reviews(self, course_id: int, page: int = 1, limit: int = 25) -> Dict[str, Any]:
        """Get reviews for a course"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/course_reviews",
                headers=self._get_headers(),
                params={"query[course_id]": course_id, "page": page, "limit": limit},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    # ========== GROUPS ==========

    async def get_groups(self, page: int = 1, limit: int = 25) -> Dict[str, Any]:
        """List all groups"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/groups",
                headers=self._get_headers(),
                params={"page": page, "limit": limit},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def add_user_to_groups(self, user_id: int, group_names: List[str]) -> Dict[str, Any]:
        """Add a user to existing groups"""
        payload = {"user_id": user_id, "group_names": group_names}

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/group_users", headers=self._get_headers(), json=payload, timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    # ========== COLLECTIONS ==========

    async def get_collections(self, page: int = 1, limit: int = 25) -> Dict[str, Any]:
        """List all collections (categories)"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/collections",
                headers=self._get_headers(),
                params={"page": page, "limit": limit},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_collection(self, collection_id: int) -> Dict[str, Any]:
        """Get a specific collection"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/collections/{collection_id}", headers=self._get_headers(), timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    # ========== CUSTOM PROFILE FIELDS ==========

    async def get_custom_profile_field_definitions(self) -> Dict[str, Any]:
        """Get custom profile field definitions"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/custom_profile_field_definitions", headers=self._get_headers(), timeout=30.0
            )
            response.raise_for_status()
            return response.json()


# Instance globale
thinkific_client = ThinkificClient()
