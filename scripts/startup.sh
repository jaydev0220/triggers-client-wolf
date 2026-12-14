#!/bin/bash -e
source /opt/gow/bash-lib/utils.sh
for file in /opt/gow/startup.d/*; do
  if [[ -f $file ]]; then source "$file"; fi
done
source /opt/gow/launch-comp.sh
launcher /opt/triggers/bootstrap.sh
