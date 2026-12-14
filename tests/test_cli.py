"""Argument validation in the command-line entry point.

Each bad option must be refused by argparse (exit status 2, a message naming
the option) *before* any data are generated or any stage runs - the failure
mode being guarded against is a raw traceback from deep inside a stage.
"""

import pytest

from hiv_drc import cli


def _refused(capsys, argv: list[str]) -> str:
    with pytest.raises(SystemExit) as excinfo:
        cli.main(argv + ["--no-save"])
    assert excinfo.value.code == 2
    return capsys.readouterr().err


@pytest.mark.parametrize("stage", ["estimate", "bayes"])
def test_misspelled_fit_parameter_is_refused(capsys, stage):
    err = _refused(capsys, [stage, "--fit", "betaa"])
    assert "cannot fit ['betaa']" in err
    assert "beta" in err


def test_scale_up_parameter_is_refused_because_the_truth_has_none(capsys):
    # DRC_2020 configures no scale-up, so there is no true value to recover.
    err = _refused(capsys, ["estimate", "--fit", "alpha_ceiling"])
    assert "alpha_ceiling" in err


def test_repeated_fit_parameter_is_refused(capsys):
    err = _refused(capsys, ["estimate", "--fit", "beta", "beta"])
    assert "more than once" in err


@pytest.mark.parametrize("burn, steps", [(20, 10), (10, 10), (-1, 10)])
def test_burn_in_outside_the_chain_is_refused(capsys, burn, steps):
    err = _refused(
        capsys, ["bayes", "--mcmc-burn", str(burn), "--mcmc-steps", str(steps)]
    )
    assert "--mcmc-burn" in err


def test_fit_options_are_not_checked_when_no_fitting_stage_runs():
    # A stale --fit on a command that never fits must not block the run.
    assert cli.main(["r0", "--fit", "betaa", "--no-save"]) == 0


def test_every_fittable_name_is_a_set_parameter_with_bounds():
    from hiv_drc.estimation import PARAMETER_BOUNDS
    from hiv_drc.parameters import DRC_2020

    names = cli._fittable_names()
    assert {"beta", "alpha"} <= set(names)
    for name in names:
        assert name in PARAMETER_BOUNDS
        assert isinstance(getattr(DRC_2020, name), float)
