#include <iostream>
#include <vector>
#include <cmath>
#include <limits>

using namespace std;

struct Ambulance {
    int id;
    string driver;
    double latitude;
    double longitude;
    bool available;
    int workload;
};

double calculateDistance(
    double lat1,
    double lon1,
    double lat2,
    double lon2
) {
    double dx = lat1 - lat2;
    double dy = lon1 - lon2;

    return sqrt(dx * dx + dy * dy);
}

int findBestAmbulance(
    vector<Ambulance>& ambulances,
    double patientLat,
    double patientLon
) {
    int bestIndex = -1;
    double minimumDistance = numeric_limits<double>::max();

    for (int i = 0; i < ambulances.size(); i++) {

        if (!ambulances[i].available) {
            continue;
        }

        double distance = calculateDistance(
            ambulances[i].latitude,
            ambulances[i].longitude,
            patientLat,
            patientLon
        );

        // Simple distance-based selection
        if (distance < minimumDistance) {
            minimumDistance = distance;
            bestIndex = i;
        }
    }

    return bestIndex;
}

int main() {

    vector<Ambulance> ambulances = {
        {1, "Driver A", 22.7196, 75.8577, true, 0},
        {2, "Driver B", 22.7250, 75.8600, true, 1},
        {3, "Driver C", 22.7300, 75.8700, false, 0}
    };

    double patientLat = 22.7200;
    double patientLon = 75.8580;

    int index = findBestAmbulance(
        ambulances,
        patientLat,
        patientLon
    );

    if (index == -1) {
        cout << "No ambulance available\n";
    }
    else {
        cout << "\nBest Ambulance Found\n";
        cout << "ID: " << ambulances[index].id << endl;
        cout << "Driver: " << ambulances[index].driver << endl;
        cout << "Distance: "
             << calculateDistance(
                    ambulances[index].latitude,
                    ambulances[index].longitude,
                    patientLat,
                    patientLon
                )
             << " coordinate units\n";
    }

    return 0;
}
