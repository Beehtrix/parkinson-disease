# Copyright (c) Meta Platforms, Inc. and affiliates.
# All rights reserved.
#
# This source code is licensed under the BSD-style license found in the
# LICENSE file in the root directory of this source tree.

"""MotorAssistEnv: an OpenEnv environment for adaptive closed-loop Deep Brain Stimulation."""

from importlib.metadata import PackageNotFoundError, version

from .client import ParkinsonsMotorEnv
from .core.models import ParkinsonsMotorAction, ParkinsonsMotorObservation

try:
    __version__ = version("openenv-parkinsons_Motor")
except PackageNotFoundError:  # running from a source tree without installing
    __version__ = "0+unknown"

__all__ = [
    "ParkinsonsMotorAction",
    "ParkinsonsMotorEnv",
    "ParkinsonsMotorObservation",
    "__version__",
]
