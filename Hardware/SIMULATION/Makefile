CXX := g++
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra -pthread
TARGET := turbojet_sim
SRCS := main.cpp sim_engine.cpp
HDRS := sim_engine.hpp

all: $(TARGET)

$(TARGET): $(SRCS) $(HDRS)
	$(CXX) $(CXXFLAGS) -o $@ $(SRCS)

test: $(TARGET)
	./$(TARGET) --test

clean:
	rm -f $(TARGET)

.PHONY: all test clean
