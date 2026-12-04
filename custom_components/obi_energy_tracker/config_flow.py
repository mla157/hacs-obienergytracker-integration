"""Config flow for Obi EnergyTracker integration using OAuth2."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import (
    SOURCE_REAUTH,
    ConfigEntry,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import callback
from homeassistant.helpers import config_entry_oauth2_flow

from .api import ObiEnergyTrackerAPI, extract_account_id, extract_jwt_claims
from .const import (
    CONF_BRIDGE_ID,
    CONF_DEVICE_ID,
    CONF_LIVE_TIMEOUT_MINUTES,
    DEFAULT_LIVE_TIMEOUT_MINUTES,
    DOMAIN,
    OAUTH2_SCOPES,
)
from .oauth2 import KeycloakOAuth2Implementation, async_revoke_session
from .session import async_create_obi_session

try:
    import probatio as vol
except ModuleNotFoundError as err:
    if err.name != "probatio":
        raise
    import voluptuous as vol

_LOGGER = logging.getLogger(__name__)


class ObiEnergyTrackerConfigFlow(
    config_entry_oauth2_flow.AbstractOAuth2FlowHandler,
    domain=DOMAIN,
):
    """Handle a config flow for Obi EnergyTracker."""

    DOMAIN = DOMAIN
    VERSION = 1
    MINOR_VERSION = 2

    @staticmethod
    @callback
    def async_get_options_flow(entry: ConfigEntry) -> ObiEnergyTrackerOptionsFlow:
        """Return options flow handler."""
        return ObiEnergyTrackerOptionsFlow()

    @property
    def logger(self) -> logging.Logger:
        """Return logger."""
        return _LOGGER

    @property
    def extra_authorize_data(self) -> dict[str, Any]:
        """Extra data that needs to be appended to the authorize url."""
        return {"scope": OAUTH2_SCOPES}

    def _register_implementation(self) -> None:
        """Register the Keycloak OAuth2 implementation."""
        self.async_register_implementation(
            self.hass, KeycloakOAuth2Implementation(self.hass)
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle user initiate step: redirect to Obi Keycloak login."""
        self._register_implementation()
        return await self.async_step_pick_implementation()

    async def async_oauth_create_entry(self, data: dict[str, Any]) -> ConfigFlowResult:
        """Create entry from OAuth2 token response."""
        access_token = data.get("token", {}).get("access_token", "")
        if not access_token:
            return self.async_abort(reason="oauth_error")

        account_id = extract_account_id(access_token)

        # Test the connection and discover bridge/device IDs.
        # Use the custom session to avoid the OBI CDN ALPN issue.
        session = async_create_obi_session(self.hass)

        async def _static_token() -> str:
            return access_token

        try:
            api = ObiEnergyTrackerAPI(
                session=session,
                token_provider=_static_token,
            )

            info = await api.async_get_bridge_info()
        finally:
            await session.close()
        if not info:
            return self.async_abort(reason="cannot_connect")

        data[CONF_BRIDGE_ID] = info["bridge_id"]
        data[CONF_DEVICE_ID] = info["device_id"]

        unique_id = account_id or info["device_id"]

        if self.source == SOURCE_REAUTH:
            reauth_entry = self._get_reauth_entry()
            is_legacy = (
                "token" not in reauth_entry.data
                or "@" in str(reauth_entry.unique_id)
                or reauth_entry.unique_id == reauth_entry.data.get("email")
            )

            if is_legacy:
                # Compare email if both are present to prevent logging into a completely different account
                id_token = data.get("token", {}).get("id_token", "")
                id_claims = extract_jwt_claims(id_token) if id_token else {}
                access_claims = extract_jwt_claims(access_token)
                token_email = (
                    access_claims.get("email")
                    or id_claims.get("email")
                    or ""
                ).lower()
                legacy_email = (
                    reauth_entry.data.get("email")
                    or reauth_entry.unique_id
                    or ""
                ).lower()

                if token_email and legacy_email and token_email != legacy_email:
                    _LOGGER.warning(
                        "Reauth email mismatch: logged in as '%s', expected '%s'",
                        token_email,
                        legacy_email,
                    )
                    return self.async_abort(reason="wrong_account")

                # Migrate unique_id from email to account_id
                if unique_id:
                    self.hass.config_entries.async_update_entry(
                        reauth_entry, unique_id=unique_id
                    )
                    await self.async_set_unique_id(unique_id)

                new_data = {**reauth_entry.data, **data}
                new_data.pop("password", None)
                new_data.pop("email", None)
                return self.async_update_reload_and_abort(reauth_entry, data=new_data)

            # Standard OAuth2 re-authentication
            if unique_id:
                await self.async_set_unique_id(unique_id)
            if reauth_entry.unique_id is not None and unique_id is None:
                return self.async_abort(reason="wrong_account")
            self._abort_if_unique_id_mismatch(reason="wrong_account")
            return self.async_update_reload_and_abort(reauth_entry, data=data)

        if unique_id:
            await self.async_set_unique_id(unique_id)
            self._abort_if_unique_id_configured()
        else:
            self._async_abort_entries_match()

        return self.async_create_entry(
            title="OBI Energy Tracker",
            data=data,
        )

    async def async_step_reauth(
        self, entry_data: dict[str, Any]
    ) -> ConfigFlowResult:
        """Handle reauthorization request."""
        self._register_implementation()
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm reauth dialog."""
        if user_input is None:
            return self.async_show_form(step_id="reauth_confirm")

        return await self.async_step_pick_implementation()


class ObiEnergyTrackerOptionsFlow(OptionsFlowWithReload):
    """Handle options flow for Obi EnergyTracker."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose whether to configure live mode or log out."""
        return self.async_show_menu(
            step_id="init", menu_options=["live_timeout", "logout"]
        )

    async def async_step_live_timeout(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Configure the live mode timeout in minutes."""
        options = self.config_entry.options
        if user_input is not None:
            return self.async_create_entry(title="", data={**options, **user_input})

        return self.async_show_form(
            step_id="live_timeout",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_LIVE_TIMEOUT_MINUTES,
                        default=options.get(
                            CONF_LIVE_TIMEOUT_MINUTES, DEFAULT_LIVE_TIMEOUT_MINUTES
                        ),
                    ): vol.All(int, vol.Range(min=0)),
                }
            ),
        )

    async def async_step_logout(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Allow user to revoke session and log in again."""
        if user_input is None:
            return self.async_show_form(step_id="logout", data_schema=vol.Schema({}))

        await async_revoke_session(self.hass, self.config_entry)
        self.config_entry.async_start_reauth(self.hass)
        return self.async_abort(reason="logged_out")
