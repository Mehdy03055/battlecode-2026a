#include <cambc.h>
#include <iostream>
#include <memory>
#include "draft.h"
#include "phase.h"
#include "policy.h"
#include "policies/baseline.h"
#include "policies/bank.h"
#include "policies/dense.h"
#include "policies/hub.h"
#include "policies/wide.h"
#include "policies/dominant.h"

struct Runner { virtual ~Runner()=default;virtual void turn()=0; };
template<class T> struct PolicyRunner final:Runner { T bot;void turn() override {bot.play_turn();} };

int main() {
    std::unique_ptr<Runner> runner;
    while(true) {
        try {
            if(cambc::is_draft())play_draft();
            else {
                if(!runner) {
                    switch(recorded_policy()) {
                        case Policy::bank:runner=std::make_unique<PolicyRunner<BankBot>>();break;
                        case Policy::dense:runner=std::make_unique<PolicyRunner<DenseBot>>();break;
                        case Policy::hub:runner=std::make_unique<PolicyRunner<HubBot>>();break;
                        case Policy::wide:runner=std::make_unique<PolicyRunner<WideBot>>();break;
                        case Policy::dominant:runner=std::make_unique<PolicyRunner<DominantBot>>();break;
                        default:runner=std::make_unique<PolicyRunner<BaselineBot>>();break;
                    }
                }
                runner->turn();
            }
        } catch(const std::exception& e) {
            std::cout<<"bot error: "<<e.what()<<" phase="<<wolves::phase<<" fuel="<<cambc::fuel_remaining()<<" round="<<cambc::round_number()<<std::endl;
        } catch(...) {std::cout<<"bot error: unknown exception"<<std::endl;}
        cambc::end_turn();
    }
}
