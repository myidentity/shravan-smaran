"""Several things for Sarvam side by side."""

import asyncio

MOST = 4  # Sarvam refuses the sixth request at once, and one that broke off may still be under way there


async def at_once(jobs):
    """What each of these gives, in their order. A job has one request out at a time, and never more than four run. What goes wrong in one ends
    them all, and is raised."""
    places = asyncio.Semaphore(MOST)

    async def in_turn(job):
        async with places:
            return await job()

    try:
        async with asyncio.TaskGroup() as group:
            tasks = [group.create_task(in_turn(job)) for job in jobs]
    except ExceptionGroup as several:
        raise several.exceptions[0] from None
    return [task.result() for task in tasks]
