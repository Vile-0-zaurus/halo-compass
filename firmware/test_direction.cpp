// Host unit tests for firmware/halo_direction.h.
// Build and run:  g++ -std=c++17 -Wall -Wextra -Werror firmware/test_direction.cpp -o test_direction && ./test_direction
#include "halo_direction.h"
#include <cmath>
#include <cstdio>

static int fails = 0, runs = 0;
#define CHECK(cond) do { ++runs; if (!(cond)) { ++fails; std::printf("FAIL %s:%d  %s\n", __FILE__, __LINE__, #cond); } } while (0)
static bool near(double a, double b, double eps = 1e-9) { return std::fabs(a - b) < eps; }

int main() {
    using namespace halo;

    // wrap360 / angle_diff
    CHECK(near(wrap360(0), 0));
    CHECK(near(wrap360(360), 0));
    CHECK(near(wrap360(-90), 270));
    CHECK(near(wrap360(725), 5));
    CHECK(near(angle_diff(10, 350), 20));
    CHECK(near(angle_diff(350, 10), -20));
    CHECK(near(angle_diff(180, 0), 180));

    // straight ahead and the 8 motor centres
    for (int m = 0; m < kMotors; ++m) CHECK(motor_for(m * 45.0) == m);

    // sector edges: motor 0 owns 337.5..22.5 (upper edge goes to the next motor)
    CHECK(motor_for(22.4) == 0);
    CHECK(motor_for(22.5) == 1);
    CHECK(motor_for(337.5) == 0);
    CHECK(motor_for(337.4) == 7);
    CHECK(motor_for(-10) == 0);
    CHECK(motor_for(370) == 0);

    // the demo's default case: target 60 deg, facing north -> motor 1, front-right
    CHECK(motor_for(relative_direction(60, 0)) == 1);
    // turn to face east: the same target is now on the left-front
    CHECK(motor_for(relative_direction(60, 90)) == 7);
    // target behind: back motor (inside the main pod)
    CHECK(motor_for(relative_direction(10, 190)) == 4);

    // hysteresis: hold motor 0 just past its edge, switch when clearly past
    CHECK(motor_with_hysteresis(25, 0, 5) == 0);
    CHECK(motor_with_hysteresis(28, 0, 5) == 1);
    CHECK(motor_with_hysteresis(335, 0, 5) == 0);
    CHECK(motor_with_hysteresis(330, 0, 5) == 7);
    CHECK(motor_with_hysteresis(100, -1, 5) == 2);   // no motor yet

    // bearings on the equator and a meridian
    CHECK(near(bearing_deg(0, 0, 1, 0), 0, 1e-6));     // north
    CHECK(near(bearing_deg(0, 0, 0, 1), 90, 1e-6));    // east
    CHECK(near(bearing_deg(1, 0, 0, 0), 180, 1e-6));   // south
    CHECK(near(bearing_deg(0, 1, 0, 0), 270, 1e-6));   // west
    // small step north-east at mid latitude: between north and east
    double b = bearing_deg(54.0, 25.0, 54.001, 25.001);
    CHECK(b > 0 && b < 90);

    std::printf("%d checks, %d failed\nFIRMWARE_TEST_EXIT: %d\n", runs, fails, fails ? 1 : 0);
    return fails ? 1 : 0;
}
