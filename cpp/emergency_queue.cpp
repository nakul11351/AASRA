#include <iostream>
#include <queue>
#include <vector>
#include <string>

using namespace std;

struct Emergency {
    int id;
    string patient_name;
    string severity;
    int priority;
};

struct EmergencyComparator {
    bool operator()(Emergency a, Emergency b) {
        return a.priority > b.priority;
    }
};

class EmergencyQueue {
private:
    priority_queue<
        Emergency,
        vector<Emergency>,
        EmergencyComparator
    > emergencies;

public:
    void addEmergency(Emergency e) {
        emergencies.push(e);
        cout << "Emergency added successfully\n";
    }

    void processEmergency() {
        if (emergencies.empty()) {
            cout << "No pending emergencies\n";
            return;
        }

        Emergency e = emergencies.top();
        emergencies.pop();

        cout << "\nProcessing Emergency\n";
        cout << "ID: " << e.id << endl;
        cout << "Patient: " << e.patient_name << endl;
        cout << "Severity: " << e.severity << endl;
        cout << "Priority: " << e.priority << endl;
    }

    void displaySize() {
        cout << "Pending emergencies: "
             << emergencies.size() << endl;
    }
};

int main() {

    EmergencyQueue queue;

    queue.addEmergency({101, "Patient A", "LOW", 4});
    queue.addEmergency({102, "Patient B", "CRITICAL", 1});
    queue.addEmergency({103, "Patient C", "HIGH", 2});
    queue.addEmergency({104, "Patient D", "MEDIUM", 3});

    queue.displaySize();

    while (true) {
        cout << "\n1. Process Emergency";
        cout << "\n2. Exit";
        cout << "\nEnter choice: ";

        int choice;
        cin >> choice;

        if (choice == 1) {
            queue.processEmergency();
        }
        else if (choice == 2) {
            break;
        }
        else {
            cout << "Invalid choice\n";
        }
    }

    return 0;
}
