@echo off
rem Normal profile: the global config plus the shared context-notes overlay.
rem Asks before destructive and external actions, and before writes outside the
rem project root.
omp --config "%USERPROFILE%\.omp\profiles\context.yml" %*
