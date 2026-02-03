"""
Auto-generated middleware file
Contains middleware functions and groups defined in the collection
"""

import os
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable, List, Dict, Any
import jwt
from clerk_backend_api import Clerk
from clerk_backend_api.security.types import AuthenticateRequestOptions
import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from textwrap import dedent


# Middleware: CORS Middleware
# Slug: cors_middleware
async def cors_middleware(request: Request) -> Dict[str, Any]:
    """
    CORS Middleware
    Generated from middleware ID: mid_0b41efe56c9640e28189d471b3560fd7
    """
    try:

        def setup_cors_middleware(app: FastAPI):
            """
            Setup CORS middleware with configuration from environment variables
            """

            # Get CORS configuration from environment variables
            origins = os.getenv("CORS_ORIGIN", "*").split(",")
            methods = os.getenv("CORS_METHOD", "GET,POST,PUT,DELETE,OPTIONS").split(",")
            allowed_headers = os.getenv("CORS_HEADERS", "*").split(",")
            exposed_headers = (
                os.getenv("CORS_EXPOSED_HEADERS", "").split(",")
                if os.getenv("CORS_EXPOSED_HEADERS")
                else []
            )
            credentials = os.getenv("CORS_CREDENTIALS", "false").lower() == "true"
            max_age = int(os.getenv("CORS_MAX_AGE", "3600"))

            # Add CORS middleware
            app.add_middleware(
                CORSMiddleware,
                allow_origins=origins,
                allow_credentials=credentials,
                allow_methods=methods,
                allow_headers=allowed_headers,
                expose_headers=exposed_headers,
                max_age=max_age,
            )

            return app

        return {}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware: Auth Package Middleware
# Slug: auth_package_middleware
async def auth_package_middleware(request: Request) -> Dict[str, Any]:
    """
    Auth Package Middleware
    Generated from middleware ID: mid_05d6a6f5a49a4f60ba87a965915a4434
    """
    try:
        # Authorization:Bearer {{token}} = request.headers.get('Authorization')

        import logging
        import os
        import jwt
        from fastapi import HTTPException
        from sqlalchemy import text
        from database import SessionLocal

        # Configure logging
        logger = logging.getLogger(__name__)

        # Define public paths that don't require authentication
        public_paths = [
            "/mayson/auth/user/register",
            "/mayson/auth/user/login",
            "/docs",
            "/openapi.json",
            "/redoc",
            "/metrics",
            "/health",
            "/healthz",
            "/favicon.ico",
        ]

        # Get the request path
        request_path = request.url.path

        # Check if any public path is in the request path
        if any(public_path in request_path for public_path in public_paths):
            logger.debug(f"Skipping authentication for public path: {request_path}")
            return {}

        # Get configuration from environment variables
        auth_package_secret_key = dedent(
            """-----BEGIN PUBLIC KEY-----
        MIICIjANBgkqhkiG9w0BAQEFAAOCAg8AMIICCgKCAgEAsMIex87+BaYlzzKTtAkz
        yacY6z1e5/HH8GKK6b34LPNOnDML7jk65IpOkq5KuIFh4NZG4vROTHhJP82yyquA
        mh178PNdjSRbAQD3Lssy4oXdAEH7kRjCCbZYMo2S8vBGY+yVBRNFVl/FEYTVi3mv
        b4lE7YT5eEFNLpmgohlOaAdkDSpVbEDaBRp5Gr1Yab4KPbPA42a05xMQo+2ncC1l
        EH15Tt31V8QcV92XxxRDT9n57O5/ChXNiK7BYbG9ib4/T4WsdPLIJDjOmjheWsOE
        rU5a+3oGo0K6zJ3BVqVgfCzgK7vnQRyfP6OmZqPJl62/fg2UA88EHJDnAQQa/l1R
        qFF7rcD7zsypu1zqyoUOifK8CZ30ofZ+nLQZzD3u6oXGyrcfT/eWFigeQnMZYHud
        552CHpic6ifKO3j1R1h4wjX4RygQJpchfaDdV9Iri9HEERB27UFoRGXgwWrIggza
        ZAiPREonxoceOCOttCIQFIvD8ismrjD6u3chu+JnydiEZCx6bUnDDK7/XgO2nDCv
        Y33ffJpvO+pgg4eQ5spC9jhTah5XkOawNc0tH/LX4XZuxCy7BxvAh/htLAiPPMoE
        loCvOuCSjpOBs/3uq48q9iRZYghAkNf/q7cMiPUZugEJt98A9aiftWegP6KddlR3
        wYsq2s+zupMLpG2gOeOKekMCAwEAAQ==
        -----END PUBLIC KEY-----
        """
        ).strip()
        auth_package_encryption = os.getenv("AUTH_P_ENCRYPTION", "HS256")
        auth_package_existing_db = (
            os.getenv("AUTH_P_EXISTING_DB", "true").lower() == "true"
        )
        auth_package_table_name = os.getenv("AUTH_P_TABLE_NAME", "mayson_platform_auth")
        auth_package_identity_key = os.getenv("AUTH_P_IDENTITY_KEY", "email")

        # Extract JWT token from Authorization header
        auth_header = request.headers.get("Authorization") or request.headers.get(
            "authorization"
        )

        if not auth_header:
            logger.warning(f"No Authorization header found for {request.url.path}")
            raise HTTPException(status_code=401, detail="Authorization header missing")

        # Extract token from "Bearer <token>" format
        token = None
        if auth_header.startswith("Bearer ") or auth_header.startswith("bearer "):
            token = auth_header[7:]
        else:
            token = auth_header

        try:
            # Decode and verify JWT token
            decoded_token = jwt.decode(
                token, auth_package_secret_key, algorithms=[auth_package_encryption]
            )

            logger.debug(
                f"JWT decoded successfully. Token contains: {list(decoded_token.keys())}"
            )

            # Extract user data from the 'data' field (as per your login service structure)
            if "data" not in decoded_token:
                raise HTTPException(
                    status_code=401,
                    detail="Invalid token structure: 'data' field not found",
                )

            user_data = decoded_token["data"]

            # Validate against database if enabled
            if auth_package_existing_db:
                if auth_package_identity_key not in user_data:
                    raise HTTPException(
                        status_code=401,
                        detail=f"Invalid token: required field '{auth_package_identity_key}' not found in token data",
                    )

                token_value = user_data[auth_package_identity_key]

                # Validate user exists in database
                db = SessionLocal()
                try:
                    query = text(
                        f"SELECT COUNT(*) FROM {auth_package_table_name} WHERE {auth_package_identity_key} = :value"
                    )
                    result = db.execute(query, {"value": token_value})
                    count = result.scalar()

                    if count == 0:
                        logger.warning(f"User {token_value} not found in database")
                        raise HTTPException(
                            status_code=401,
                            detail="Invalid token: user not found or inactive",
                        )

                    logger.debug(f"User {token_value} validated successfully")
                except Exception as e:
                    logger.error(f"Database validation error: {str(e)}")
                    raise HTTPException(
                        status_code=500,
                        detail="Error validating token against database",
                    )
                finally:
                    db.close()

            # Store decoded token in request state for use in route handlers
            request.state.decoded_token = decoded_token
            request.state.token_user_data = user_data
            request.state.token_user = user_data.get(auth_package_identity_key)

            logger.debug(
                f"Token validated successfully for user: {user_data.get(auth_package_identity_key)}"
            )

            return {"user_data": user_data, "decoded_token": decoded_token}

        except jwt.ExpiredSignatureError:
            logger.warning(f"JWT token has expired for {request.url.path}")
            raise HTTPException(status_code=401, detail="Token has expired")
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid JWT token for {request.url.path}: {str(e)}")
            raise HTTPException(status_code=401, detail="Invalid token")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Token validation error: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=500, detail="Internal server error during authentication"
            )

        return {}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware Group Dependency Functions


async def platform_auth_authentication_middleware_group_dependency(
    request: Request,
) -> Dict[str, Any]:
    """
    Dependency function for middleware group: platform_auth_authentication_middleware_group
    Executes all middlewares in the group in sequence
    """
    result = {}

    # Execute auth_package_middleware
    middleware_result = await auth_package_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    return result


async def default_dependency(request: Request) -> Dict[str, Any]:
    """
    Dependency function for middleware group: default
    Executes all middlewares in the group in sequence
    """
    result = {}

    # Execute cors_middleware
    middleware_result = await cors_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    return result
