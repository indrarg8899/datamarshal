"""Smoke tests for DataMarshal."""
import asyncio
from datamarshal.bus import EventBus


def test_bus_pubsub():
    bus = EventBus()

    async def roundtrip():
        await bus.publish("t", {"x": 1})
        msg = await bus.subscribe("t")
        return msg["x"]

    assert asyncio.run(roundtrip()) == 1


def test_bus_isolation():
    bus = EventBus()

    async def run():
        await bus.publish("a", {"v": 1})
        await bus.publish("b", {"v": 2})
        return bus.queue_size("a"), bus.queue_size("b")

    a, b = asyncio.run(run())
    assert a == 1 and b == 1


def test_bus_fifo():
    bus = EventBus()

    async def run():
        for i in range(5):
            await bus.publish("q", {"i": i})
        out = []
        for _ in range(5):
            out.append((await bus.subscribe("q"))["i"])
        return out

    assert asyncio.run(run()) == [0, 1, 2, 3, 4]
