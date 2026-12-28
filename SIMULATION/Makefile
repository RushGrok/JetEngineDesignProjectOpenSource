CXX := g++
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra -pthread
TARGET := turbojet_sim
SRCS := main.cpp sim_engine.cpp
HDRS := sim_engine.hpp
WASM_DIR := ../docs
WASM_JS := $(WASM_DIR)/turbojet_sim.js

all: $(TARGET)

$(TARGET): $(SRCS) $(HDRS)
	$(CXX) $(CXXFLAGS) -o $@ $(SRCS)

test: $(TARGET)
	./$(TARGET) --test

wasm: $(WASM_JS)

$(WASM_JS): sim_engine.cpp sim_engine.hpp wasm_api.cpp
	em++ -std=c++17 -O2 sim_engine.cpp wasm_api.cpp \
		-s WASM=1 \
		-s MODULARIZE=1 \
		-s EXPORT_NAME=createTurbojetSim \
		-s EXPORTED_FUNCTIONS='["_sim_solve_json","_sim_spec_json","_malloc","_free"]' \
		-s EXPORTED_RUNTIME_METHODS='["ccall","cwrap","UTF8ToString"]' \
		-s ALLOW_MEMORY_GROWTH=1 \
		-s ENVIRONMENT=web \
		-o $(WASM_JS)
	cp panel.html $(WASM_DIR)/simulation.html

clean:
	rm -f $(TARGET)

.PHONY: all test wasm clean
