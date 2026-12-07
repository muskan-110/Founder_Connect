from abc import ABC, abstractmethod
from typing import Iterable

from ..models.startup import DiscoveredStartup


class StartupDiscoveryAdapter(ABC):
    @abstractmethod
    def discover(self) -> Iterable[DiscoveredStartup]:
        raise NotImplementedError
