from math import sin, cos, radians, degrees, floor

N = int | float


def r_theta(angle: float, a: float, b: float):
    # Radius of ellipse in polar co-ordinates
    return a * b / ((b * cos(angle)) ** 2 + (a * sin(angle)) ** 2) ** 0.5


def ellipse_to_cartesian_component(component: str, angle: N, a: N, b: N, deg: bool = True, dp=14) -> float:
    """
    Calculate the cartesian co-ordinates of a point on an ellipse

    :param component: 'x' or 'y' direction
    :param angle: angle of component
    :param a: ellipse radius in x direction
    :param b: ellipse radius in y direction
    :param deg: angle supplied in degrees or radians (default to degrees)
    :param dp: No. decimal places (default 14)
    :return: x or y component
    """
    fn = {'x': cos, 'y': sin}
    if deg:
        angle = radians(angle)
    return round(fn[component](angle) * r_theta(angle, a, b), dp)


def ellipse_to_cartesian_components(angle: N, a: N, b: N, deg: bool = True, dp=14):
    """
    Calculate the cartesian co-ordinates of a point on an ellipse

    :param angle: angle of component
    :param a: ellipse radius in x direction
    :param b: ellipse radius in y direction
    :param deg: angle supplied in degrees or radians (default to degrees)
    :param dp: No. decimal places (default 14)
    :return: tuple of x, y components
    """
    x = ellipse_to_cartesian_component('x', angle, a, b, deg, dp)
    y = ellipse_to_cartesian_component('y', angle, a, b, deg, dp)
    return x, y


def variable_radius_ellipse_to_cartesian_components(angle: N, a_pos: N, a_neg: N, b_pos: N, b_neg: N,
                                                    deg=True, dp=14) -> tuple[float, float]:
    """
    Cartesian components of an ellipse defined by variable radius components

    :param angle: angle of component
    :param a_pos: ellipse radius in +ve x direction
    :param a_neg: ellipse radius in -ve x direction
    :param b_pos: ellipse radius in +ve y direction
    :param b_neg: ellipse radius in -ve y direction
    :param deg: angle supplied in degrees or radians (default to degrees)
    :param dp: No. decimal places (default 14)
    :return: tuple of x, y components
    """

    # Get quadrant: 0 = [0, 90), 1 = [90, 180), 2 = [180, 270), 3 = [270, 360). Worked out in degrees whatever the
    # input units; % 4 handles negative angles and angles of 360 or more. On the axes either neighbouring radius
    # gives the same point, because the other component is zero.
    angle_deg = angle if deg else degrees(angle)
    quadrant = floor(angle_deg / 90) % 4

    # Radii for each quadrant
    a = (a_pos, a_neg, a_neg, a_pos)[quadrant]
    b = (b_pos, b_pos, b_neg, b_neg)[quadrant]

    x = ellipse_to_cartesian_component('x', angle, a, b, deg, dp)
    y = ellipse_to_cartesian_component('y', angle, a, b, deg, dp)

    return x, y
