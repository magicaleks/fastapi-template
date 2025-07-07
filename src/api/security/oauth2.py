import json
import re

import httpx
from fastapi_oauth2.client import OAuth2Client
from fastapi_oauth2.core import OAuth2Core as _OAuth2Core
from fastapi_oauth2.exceptions import (
    OAuth2AuthenticationError,
    OAuth2Error,
    OAuth2InvalidRequestError,
)
from social_core.backends.github import GithubOAuth2
from social_core.backends.google import GoogleOAuth2
from social_core.exceptions import AuthException
from starlette.requests import Request

from src.core.config import config
from src.models.base import Locale


def oauth2_clients() -> dict[str, OAuth2Client]:
    return {
        "google-oauth2": OAuth2Client(
            backend=GoogleOAuth2,
            client_id=config().GOOGLE_OAUTH2_CLIENT_ID,
            client_secret=config().GOOGLE_OAUTH2_CLIENT_SECRET,
            redirect_uri=f"{config().MAIN_DOMAIN}/profile",
            scope=config().GOOGLE_OAUTH2_SCOPES,
        ),
        "github": OAuth2Client(
            backend=GithubOAuth2,
            client_id=config().GITHUB_OAUTH2_CLIENT_ID,
            client_secret=config().GITHUB_OAUTH2_CLIENT_SECRET,
            redirect_uri=f"{config().MAIN_DOMAIN}/profile",
            scope=config().GITHUB_OAUTH2_SCOPES,
        ),
    }


class OAuth2Core(_OAuth2Core):

    def get_redirect_uri(self, request: Request) -> str:
        return config().MAIN_DOMAIN + f"/oauth/callback/{self.provider}"

    def authorization_url_with_locale(self, request: Request, locale: Locale) -> str:
        redirect_uri = self.get_redirect_uri(request)

        oauth2_query_params = dict(
            state=f"locale:{locale}", scope=self.scope, redirect_uri=redirect_uri
        )
        oauth2_query_params.update(request.query_params)

        return str(
            self._oauth_client.prepare_request_uri(
                self._authorization_endpoint,
                **oauth2_query_params,
            )
        )

    async def token_data(self, request: Request, **httpx_client_args) -> dict:
        if not request.query_params.get("code"):
            raise OAuth2InvalidRequestError(
                400, "'code' parameter was not found in callback request"
            )
        if not request.query_params.get("state"):
            raise OAuth2InvalidRequestError(
                400, "'state' parameter was not found in callback request"
            )

        state = request.query_params.get("state")

        redirect_uri = self.get_redirect_uri(request)
        scheme = "https"
        authorization_response = re.sub(r"^https?", scheme, str(request.url))

        oauth2_query_params = dict(
            redirect_url=redirect_uri,
            client_secret=self.client_secret,
            authorization_response=authorization_response,
        )
        oauth2_query_params.update(request.query_params)

        token_url, headers, content = self._oauth_client.prepare_token_request(
            self._token_endpoint,
            **oauth2_query_params,
        )

        headers.update({"Accept": "application/json"})
        auth = httpx.BasicAuth(self.client_id, self.client_secret)
        async with httpx.AsyncClient(auth=auth, **httpx_client_args) as session:
            try:
                response = await session.post(
                    token_url, headers=headers, content=content
                )
                print(response.text, response.status_code)
                if response.status_code == 401:
                    content = re.sub(r"client_id=[^&]+", "", content)
                    response = await session.post(
                        token_url, headers=headers, content=content
                    )
                self._oauth_client.parse_request_body_response(
                    json.dumps(response.json())
                )
                user_data = self.backend.user_data(self.access_token)
                it = iter(state.split(":"))
                sub_user_data = dict(zip(it, it))
                user_data.update(sub_user_data)
                return self.standardize(user_data)
            except (OAuth2Error, httpx.HTTPError) as e:
                raise OAuth2InvalidRequestError(400, str(e))
            except (AuthException, Exception) as e:
                raise OAuth2AuthenticationError(401, str(e))
