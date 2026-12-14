from math import cos, isclose, radians, sin, sqrt

import pytest

from lowerhouse.maths.geometry.ellipse import (ellipse_to_cartesian_components,
                                               variable_radius_ellipse_to_cartesian_components as var_ellipse)

A_POS, A_NEG, B_POS, B_NEG = 1, 2, 3, 4


def radii_for(x, y):
    """The radii that apply on the side of each axis the point is on."""
    return (A_POS if x >= 0 else A_NEG), (B_POS if y >= 0 else B_NEG)


class TestVariableRadiusEllipse:

    @pytest.mark.parametrize('angle', range(0, 360, 15))
    def test_point_lies_on_its_quarter_ellipse(self, angle):
        x, y = var_ellipse(angle, A_POS, A_NEG, B_POS, B_NEG)
        a, b = radii_for(x, y)
        assert isclose((x / a) ** 2 + (y / b) ** 2, 1, rel_tol=1e-9)

    @pytest.mark.parametrize('angle', range(0, 360, 15))
    def test_point_is_in_the_direction_of_the_angle(self, angle):
        x, y = var_ellipse(angle, A_POS, A_NEG, B_POS, B_NEG)
        r = sqrt(x * x + y * y)
        assert isclose(x, r * cos(radians(angle)), abs_tol=1e-9)
        assert isclose(y, r * sin(radians(angle)), abs_tol=1e-9)

    @pytest.mark.parametrize('angle, a, b', [(45, A_POS, B_POS), (135, A_NEG, B_POS),
                                             (225, A_NEG, B_NEG), (315, A_POS, B_NEG)])
    def test_diagonals_use_that_quadrants_radii(self, angle, a, b):
        # On the diagonal |x| = |y| = ab / sqrt(a^2 + b^2)
        expected = a * b / sqrt(a * a + b * b)
        x, y = var_ellipse(angle, A_POS, A_NEG, B_POS, B_NEG)
        assert isclose(abs(x), expected) and isclose(abs(y), expected)

    def test_known_values_at_45_degrees(self):
        x, y = var_ellipse(45, 1, 2, 3, 4)
        assert isclose(x, 0.9486832980505, rel_tol=1e-9) and isclose(y, 0.9486832980505, rel_tol=1e-9)

    @pytest.mark.parametrize('angle, expected', [(0, (1, 0)), (90, (0, 3)), (180, (-2, 0)), (270, (0, -4))])
    def test_axes(self, angle, expected):
        x, y = var_ellipse(angle, A_POS, A_NEG, B_POS, B_NEG)
        assert isclose(x, expected[0], abs_tol=1e-9) and isclose(y, expected[1], abs_tol=1e-9)

    @pytest.mark.parametrize('angle', [30, 135, 200, 315])
    def test_radians_match_degrees(self, angle):
        assert var_ellipse(angle, A_POS, A_NEG, B_POS, B_NEG) == pytest.approx(
            var_ellipse(radians(angle), A_POS, A_NEG, B_POS, B_NEG, deg=False))

    @pytest.mark.parametrize('angle', [-45, 405, 720 + 200])
    def test_angles_outside_0_360_wrap(self, angle):
        assert var_ellipse(angle, A_POS, A_NEG, B_POS, B_NEG) == pytest.approx(
            var_ellipse(angle % 360, A_POS, A_NEG, B_POS, B_NEG), abs=1e-9)

    @pytest.mark.parametrize('angle', range(0, 360, 30))
    def test_equal_radii_match_the_plain_ellipse(self, angle):
        assert var_ellipse(angle, 2, 2, 5, 5) == pytest.approx(ellipse_to_cartesian_components(angle, 2, 5), abs=1e-9)
