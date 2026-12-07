"""Wyze Cam Pan v1 motorized turntable controller with cord-unwind protection."""
from __future__ import annotations

import asyncio
import httpx

from wyzescan.config import TurntableConfig


class WyzePanTurntable:
    """Controls the horizontal stepper motor inside a Thingino-flashed Wyze Cam Pan v1."""

    def __init__(
        self,
        config: TurntableConfig | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.config = config or TurntableConfig()
        self._transport = transport
        self.cumulative_steps: int = 0
        self.cumulative_degrees: float = 0.0

    def degrees_to_steps(self, degrees: float) -> int:
        """Convert angular rotation in degrees to integer stepper increments."""
        return round((degrees / 360.0) * self.config.steps_per_360)

    async def _send_motor_steps(self, steps: int) -> None:
        if steps == 0:
            return
        url = f"http://{self.config.hostname}:{self.config.http_port}/cgi-bin/motor.cgi"
        async with httpx.AsyncClient(timeout=10.0, transport=self._transport) as client:
            resp = await client.get(url, params={"cmd": "step", "x": str(steps), "y": "0"})
            resp.raise_for_status()

    async def step_angle(self, degrees: float) -> int:
        """Step the Wyze Cam Pan horizontally by `degrees` and wait for vibration settling."""
        steps = self.degrees_to_steps(degrees)
        await self._send_motor_steps(steps)
        self.cumulative_steps += steps
        self.cumulative_degrees += (steps / self.config.steps_per_360) * 360.0
        if self.config.settle_seconds > 0:
            await asyncio.sleep(self.config.settle_seconds)
        return steps

    async def rewind_home(self) -> int:
        """Unwind accumulated rotation back to 0° so the power cable never tangles."""
        rewind_steps = -self.cumulative_steps
        if rewind_steps != 0:
            await self._send_motor_steps(rewind_steps)
            self.cumulative_steps = 0
            self.cumulative_degrees = 0.0
            if self.config.settle_seconds > 0:
                await asyncio.sleep(self.config.settle_seconds)
        return rewind_steps
