"""
DOCUMENTIQ - Base Processing Service

Defines the common interface for every processing service
within the DOCUMENTIQ pipeline.

Every processing module must inherit from BaseService.

Author:
    DOCUMENTIQ Engineering Team
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from app.core.pipeline.context import PipelineContext
from app.core.pipeline.response import ModuleResponse


class BaseService(ABC):
    """
    Abstract base class for all DOCUMENTIQ processing services.

    Every processing module should inherit from this class and
    implement the `process` method.
    """

    @property
    def service_name(self) -> str:
        """
        Returns the class name of the service.

        Can be overridden if a custom service name is required.
        """
        return self.__class__.__name__

    @abstractmethod
    def process(
        self,
        context: PipelineContext,
    ) -> ModuleResponse:
        """
        Execute the processing logic for this service.

        Parameters
        ----------
        context:
            The shared PipelineContext flowing through the pipeline.

        Returns
        -------
        ModuleResponse
            Standardized module execution result.
        """
        raise NotImplementedError