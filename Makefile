EXEC = docker compose exec mpi
up:    ; docker compose up -d --build
run:   ; $(EXEC) python3 src/serial/serial_pi.py --samples 1000000 && $(EXEC) mpirun --oversubscribe -np 4 python3 src/distributed/mpi_pi.py --samples 1000000
test:  ; $(EXEC) python3 tests/test_correctness.py
bench: ; $(EXEC) bash benchmarks/run_benchmarks.sh
down:  ; docker compose down
