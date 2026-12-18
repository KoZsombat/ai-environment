@echo off
rem Launch omp with the auto approval profile: no prompts for write or exec.
rem The guard blocks .env reads and writes outside the project root.
set OMP_GUARD_PROFILE=auto
omp --config "%USERPROFILE%\.omp\profiles\context.yml" --config "%USERPROFILE%\.omp\profiles\auto.yml" %*
