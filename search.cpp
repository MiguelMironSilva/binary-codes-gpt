// Local search for independent sets in J(17,5). Compile with C++17.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
constexpr int n = 17, count = 6188, degree = 60, target = 445;
using Id = int;
using Code = std::vector<int>;
std::array<int, count> mask;
std::array<Id, 1 << n> index_of;
std::array<std::array<Id, degree>, count> neighbors;

void build_graph() {
    index_of.fill(-1);
    int total = 0;
    for (int b = 0; b < (1 << n); ++b) {
        if (std::bitset<n>(b).count() == 5) {
            index_of[b] = total;
            mask.at(total++) = b;
        }
    }
    if (total != count) throw std::logic_error("incorrect number of words");
    for (int v = 0; v < count; ++v) {
        int k = 0;
        for (int i = 0; i < n; ++i) if (mask[v] & (1 << i)) {
            for (int j = 0; j < n; ++j) if (!(mask[v] & (1 << j))) {
                neighbors[v].at(k++) = index_of[mask[v] ^ (1 << i) ^ (1 << j)];
            }
        }
        if (k != degree) throw std::logic_error("incorrect degree");
    }
}

Code read_code(const std::string& path) {
    std::ifstream in(path);
    Code result;
    std::string line;
    while (std::getline(in, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.size() != n || line.find_first_not_of("01") != std::string::npos)
            throw std::runtime_error("expected 17 binary digits");
        int v = index_of[std::bitset<n>(line).to_ulong()];
        if (v < 0) throw std::runtime_error("incorrect weight");
        result.push_back(v);
    }
    if (!in.eof() || result.empty()) throw std::runtime_error("cannot read code");
    return result;
}

// A vertex outside the packing has at most five blockers, one per four-subset.
// Each bucket supports insertion, removal and random sampling in constant time.
struct Packing {
    std::array<Code, 6> bucket;
    std::array<int, count> position{}, blockers{}, unique_xor{};
    std::array<bool, count> present{};
    int size = 0;
    int lost = 0;
    std::array<bool, count> original{};

    void attach(int v) {
        auto& b = bucket[blockers[v]];
        position[v] = static_cast<int>(b.size());
        b.push_back(v);
    }
    void detach(int v) {
        auto& b = bucket[blockers[v]];
        b[position[v]] = b.back();
        position[b.back()] = position[v];
        b.pop_back();
    }
    void change(int v, int step) {
        for (int w : neighbors[v]) {
            detach(w);
            blockers[w] += step;
            unique_xor[w] ^= v;
            attach(w);
        }
        size += step;
        if (original[v]) lost -= step;
    }
    void add(int v) {
        if (present[v] || blockers[v]) throw std::logic_error("incompatible insertion");
        detach(v);
        present[v] = true;
        change(v, 1);
    }
    void remove(int v) {
        if (!present[v]) throw std::logic_error("absent word");
        present[v] = false;
        change(v, -1);
        attach(v);
    }
    explicit Packing(const Code& start) {
        for (int i = 0; i < count; ++i) attach(i);
        for (int v : start) add(v);
        original = present;
    }
    Code snapshot() const {
        Code result;
        for (int i = 0; i < count; ++i) if (present[i]) result.push_back(i);
        if (static_cast<int>(result.size()) != size) throw std::logic_error("size mismatch");
        return result;
    }
};

class Search {
    std::mt19937 rng;
    Packing current;
    std::array<std::uint64_t, count> tabu{};
    std::array<std::uint64_t, 6> moves{};
    const Code& initial;
    std::uint64_t tick = 0, restarts = 0;
    int best, changed = 0;

    // Prefer a word which has been out of the code for a while. A tabu
    // expiration is only a preference, so even a short bucket is usable.
    int choose(int k) {
        const Code& options = current.bucket[k];
        int candidate = options[rng() % options.size()];
        for (int trial = 0; trial < 7 && tabu[candidate] > tick; ++trial) {
            int v = options[rng() % options.size()];
            if (tabu[v] < tabu[candidate]) candidate = v;
        }
        return candidate;
    }
    void eject(int v) {
        current.remove(v);
        tabu[v] = tick + 4 + rng() % 48;
    }
    void exchange(int k) {
        int v = choose(k);
        if (k == 1) eject(current.unique_xor[v]);
        if (k >= 2) {
            for (int w : neighbors[v]) if (current.present[w]) eject(w);
        }
        current.add(v);
        ++moves[k];
    }
public:
    Search(const Code& start, std::uint32_t seed)
        : rng(seed), current(start), initial(start), best(current.size) {}

    Code run(std::uint64_t steps) {
        Code result = initial;
        // Alternate long walks at constant size with more disruptive moves.
        // A restart restores the seed to avoid drifting to sparse packings.
        for (tick = 1; tick <= steps && best < target; ++tick) {
            int k = 0;
            if (current.bucket[0].empty()) {
                int rate = (restarts % 3 == 0 ? 48 : restarts % 3 == 1 ? 16 : 6);
                k = (rng() % rate == 0) ? (rng() % 5 == 0 ? 3 : 2) : 1;
                while (k < 5 && current.bucket[k].empty()) ++k;
                if (current.bucket[k].empty()) k = 1;
                while (k <= 5 && current.bucket[k].empty()) ++k;
                if (k > 5) break;
            }
            exchange(k);
            if (current.size > best || (current.size == best && current.lost > changed)) {
                best = current.size;
                changed = current.lost;
                result = current.snapshot();
            }
            if (current.size + 7 < best || tick % 30000 == 0) {
                current = Packing(initial);
                tabu.fill(0);
                ++restarts;
            }
        }
        std::cout << "best " << best << ", omitted seed words " << changed
                  << ", restarts " << restarts << "\nmoves by blockers";
        for (auto m : moves) std::cout << ' ' << m;
        std::cout << '\n';
        return result;
    }
};
} // namespace

int main(int argc, char** argv) {
    if (argc != 5) {
        std::cerr << "Usage: search INPUT OUTPUT STEPS SEED\n";
        return 2;
    }
    try {
        build_graph();
        const Code initial = read_code(argv[1]);
        const auto steps = std::stoull(argv[3]);
        const auto seed = std::stoul(argv[4]);
        if (std::string(argv[3]).front() == '-' || steps > 1000000000000ULL ||
            seed > UINT32_MAX) throw std::runtime_error("bad steps or seed");
        Search search(initial, static_cast<std::uint32_t>(seed));
        const Code result = search.run(steps);
        const Packing checked(result);
        if (std::ifstream(argv[2])) throw std::runtime_error("output already exists");
        std::ofstream out(argv[2]);
        for (int v : checked.snapshot()) out << std::bitset<n>(mask[v]) << '\n';
        out.close();
        if (!out) throw std::runtime_error("cannot write code");
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
