// Passive opponent: drafts and stays on spawn. Measures pure farming speed.
#include <cambc.h>
#include <algorithm>
namespace bc = cambc;
int main() {
    while (true) {
        if (bc::is_draft()) {
            using D = bc::champion_draft;
            const D order[] = {D::willow, D::prism, D::marcella, D::vesper_vale, D::ryth};
            const auto mine = bc::draft::current_draft(bc::team::ally);
            for (auto p : order)
                if (std::find(mine.begin(), mine.end(), p) == mine.end()) { bc::draft::pick(p); break; }
        }
        bc::end_turn();
    }
}
