#include <iostream>
#include <vector>
#include <queue>
#include <climits>

using namespace std;

void dijkstra(
    int vertices,
    vector<vector<pair<int, int>>>& graph,
    int source
) {

    vector<int> distance(vertices, INT_MAX);

    priority_queue<
        pair<int, int>,
        vector<pair<int, int>>,
        greater<pair<int, int>>
    > pq;

    distance[source] = 0;
    pq.push({0, source});

    while (!pq.empty()) {

        int currentDistance = pq.top().first;
        int currentNode = pq.top().second;

        pq.pop();

        if (currentDistance > distance[currentNode]) {
            continue;
        }

        for (auto edge : graph[currentNode]) {

            int nextNode = edge.first;
            int weight = edge.second;

            if (distance[currentNode] + weight <
                distance[nextNode]) {

                distance[nextNode] =
                    distance[currentNode] + weight;

                pq.push({
                    distance[nextNode],
                    nextNode
                });
            }
        }
    }

    cout << "\nShortest distances from source:\n";

    for (int i = 0; i < vertices; i++) {
        cout << "Node " << i << ": ";

        if (distance[i] == INT_MAX) {
            cout << "Unreachable";
        }
        else {
            cout << distance[i];
        }

        cout << endl;
    }
}

int main() {

    int vertices = 5;

    vector<vector<pair<int, int>>> graph(vertices);

    graph[0].push_back({1, 4});
    graph[0].push_back({2, 2});

    graph[1].push_back({2, 1});
    graph[1].push_back({3, 5});

    graph[2].push_back({3, 8});
    graph[2].push_back({4, 10});

    graph[3].push_back({4, 2});

    dijkstra(vertices, graph, 0);

    return 0;
}
