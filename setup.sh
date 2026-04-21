#!/usr/bin/env bash

mkdir -p src/domain/{model,services,value_objects}
touch src/domain/model/{genotype.py,mlp.py,experiment.py}
touch src/domain/services/{training_service.py,evolution_service.py,evaluation_service.py}
touch src/domain/value_objects/{experiment_config.py,generation_result.py,final_result.py}

mkdir -p src/applications/{use_cases,ports}
touch src/applications/use_cases/{run_experiment.py,get_experiment_status.py}
touch src/applications/ports/{event_publisher.py,experiment_store.py}

mkdir -p src/infrastructure/{events,runners,data}
touch src/infrastructure/events/{stdout_event_publisher.py,in_memory_event_store.py,sse_event_broker.py}
touch src/infrastructure/runners/{sub_process_runner.py}
touch src/infrastructure/data/{csv_loader.py,incremental_splitter.py}

mkdir -p src/interfaces/{cli,http}
touch src/interfaces/cli/{bullinaria_neuroevo_live.py}
touch src/interfaces/http/server.py

mkdir -p src/shared/{utils,constants}
touch src/shared/utils/{math_utils.py,time_utils.py}
touch src/shared/constants/events.py

mkdir -p dashboard
touch dashboard/index.html

mkdir -p dashboard/assets/libs
touch dashboard/assets/libs/chart.umd.js

mkdir -p dashboard/css
touch dashboard/css/{base.css,theme.css,layout.css,cards.css,metrics.css,charts.css,components.css}

mkdir -p dashboard/js
touch dashboard/js/app.js

mkdir -p dashboard/js/state
touch dashboard/js/state/dashboard-state.js

mkdir -p dashboard/js/api
touch dashboard/js/api/event-stream.js

mkdir -p dashboard/js/charts
touch dashboard/js/charts/{fitness-chart.js,session-chart.js}

mkdir -p dashboard/js/renderers
touch dashboard/js/renderers/{metrics-renderer.js,progress-renderer.js,architecture-renderer.js,population-renderer.js,flow-renderer.js,genotype-renderer.js,final-banner-renderer.js,log-renderer.js}

mkdir -p dashboard/js/utils
touch dashboard/js/utils/{dom.js,formatters.js,colors.js}

mkdir -p data/{raw,processed}

mkdir -p test/{unit,integration,fixtures}

touch requirements.txt
touch README.md
touch run.py