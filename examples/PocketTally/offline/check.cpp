#include "Model.hpp"
int QSettings::disk = -1;
int QSettings::writes = 0;
static int events;
void Model::changed() {
    ++events;
    assert(QSettings::disk==count());
}
int main() {
    {
        Model first(0);
        assert(first.count()==0);
        first.reset();
        assert(!events);
        first.increment();
        first.increment();
        assert(first.count()==2);
    }
    {
        Model second(0);
        assert(second.count()==2);
        second.reset();
        assert(second.count()==0);
    }
    assert(Model(0).count()==0);
    QSettings::disk=999998;
    Model limit(0);
    limit.increment();
    limit.increment();
    assert(limit.count()==999999 && !limit.canIncrement());
    limit.reset();
    assert(limit.count()==0 && limit.canIncrement());
    assert(events==5 && QSettings::writes==events);
}
