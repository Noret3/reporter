from settings.base import SETTINGS
from taskiq import TaskiqEvents, TaskiqState
from taskiq_redis import ListQueueBroker

taskiq_broker = ListQueueBroker(
    url=SETTINGS.redis_url(3),
    queue_name=SETTINGS.task_iq_queue,
)


@taskiq_broker.on_event(TaskiqEvents.WORKER_SHUTDOWN)
async def on_worker_shutdown(state: TaskiqState) -> None:
    from db.session import engine

    await engine.dispose()
