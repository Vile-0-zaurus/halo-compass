// Halo Compass: firmware core logic (direction -> motor).
// Concept design, not prototype-validated. Pure C++17, no Arduino headers, so it is
// unit-tested on a PC (firmware/test_direction.cpp) and can be included in an Arduino sketch.
//
// Conventions (same as the CAD model, blueprint sheet 03 and the demo):
//   - angles in degrees, 0 = north for bearings and headings, clockwise positive
//   - motor 0 at the navel (front), then clockwise seen from above: 1 front-right,
//     2 right, 3 back-right, 4 back (inside the main pod), 5 back-left, 6 left, 7 front-left
//   - relative direction = target bearing - wearer heading, wrapped to [0, 360)
#pragma once
#include <cmath>

namespace halo {

constexpr int kMotors = 8;
constexpr double kSector = 360.0 / kMotors;   // 45 degrees per motor

// Wrap any angle to [0, 360).
inline double wrap360(double deg) {
    double a = std::fmod(deg, 360.0);
    if (a < 0) a += 360.0;
    if (a >= 360.0) a -= 360.0;   // fmod rounding guard
    return a;
}

// Signed smallest difference a - b, in (-180, 180].
inline double angle_diff(double a, double b) {
    double d = wrap360(a - b);
    return d > 180.0 ? d - 360.0 : d;
}

// Direction to walk, relative to the way the wearer faces.
inline double relative_direction(double target_bearing_deg, double heading_deg) {
    return wrap360(target_bearing_deg - heading_deg);
}

// Nearest motor for a relative direction: each motor owns a 45 degree sector
// centred on it (motor 0 owns 337.5..22.5).
inline int motor_for(double relative_deg) {
    int m = static_cast<int>(std::floor((wrap360(relative_deg) + kSector / 2) / kSector));
    return m % kMotors;
}

// Same, with hysteresis: keep the current motor until the direction leaves its sector by
// more than margin_deg. Stops two motors flickering when the wearer walks along a boundary.
// current < 0 means "no motor yet".
inline int motor_with_hysteresis(double relative_deg, int current, double margin_deg) {
    if (current >= 0 && current < kMotors) {
        double off = std::fabs(angle_diff(relative_deg, current * kSector));
        if (off <= kSector / 2 + margin_deg) return current;
    }
    return motor_for(relative_deg);
}

// Initial great-circle bearing from point 1 to point 2 (latitude/longitude in degrees),
// 0 = north, clockwise. Standard spherical formula.
inline double bearing_deg(double lat1, double lon1, double lat2, double lon2) {
    const double k = 3.14159265358979323846 / 180.0;
    double p1 = lat1 * k, p2 = lat2 * k, dl = (lon2 - lon1) * k;
    double y = std::sin(dl) * std::cos(p2);
    double x = std::cos(p1) * std::sin(p2) - std::sin(p1) * std::cos(p2) * std::cos(dl);
    return wrap360(std::atan2(y, x) / k);
}

}  // namespace halo
