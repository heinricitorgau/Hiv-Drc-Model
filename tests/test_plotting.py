"""Figures over observation operators, not just raw compartments.

``plot_fit`` used to index the fitted solution by series name, which only
works for the six compartments: a fit to ``"plhiv"`` or ``"art_coverage"``
succeeded and then the figure raised ``KeyError``. The check here is against
an independent derivation - the curve drawn in the ``art_coverage`` panel must
equal ``T / (I1 + I2 + A + T)`` computed directly from the state array, not
via the operator registry the fix uses.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402

from hiv_drc import estimate_parameters, generate_observations, plotting  # noqa: E402
from hiv_drc.parameters import COMPARTMENTS  # noqa: E402


@pytest.fixture(scope="module")
def aggregate_fit():
    obs = generate_observations(
        observed=("plhiv", "art_coverage"), n_points=11, noise=0.03, seed=7
    )
    return obs, estimate_parameters(obs, max_nfev=60)


def _panel(fig, title_prefix):
    matches = [ax for ax in fig.axes if ax.get_title().startswith(title_prefix)]
    assert len(matches) == 1, [ax.get_title() for ax in fig.axes]
    return matches[0]


def test_plot_fit_draws_aggregate_observables(aggregate_fit):
    obs, result = aggregate_fit
    fig = plotting.plot_fit(obs, result)
    try:
        ax = _panel(fig, "ART coverage")
        fitted = next(line for line in ax.get_lines() if line.get_label() == "fitted model")

        y = result.solution.y
        idx = {name: COMPARTMENTS.index(name) for name in COMPARTMENTS}
        infected = y[idx["I1"]] + y[idx["I2"]] + y[idx["A"]] + y[idx["T"]]
        expected = y[idx["T"]] / infected

        np.testing.assert_allclose(fitted.get_xdata(), result.solution.t)
        np.testing.assert_allclose(fitted.get_ydata(), expected, rtol=1e-12)
        # A coverage is a fraction, so the axis must not claim millions.
        assert "fraction" in ax.get_ylabel()
        assert "millions" not in ax.get_ylabel()
    finally:
        plt.close(fig)


def test_plot_fit_keeps_compartment_labels():
    obs = generate_observations(observed=("A", "T"), n_points=11, noise=0.03, seed=7)
    result = estimate_parameters(obs, max_nfev=60)
    fig = plotting.plot_fit(obs, result)
    try:
        ax = _panel(fig, "T — on treatment")
        assert ax.get_ylabel() == "population (millions)"
    finally:
        plt.close(fig)
