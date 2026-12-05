package main

import "testing"

func TestSeven(t *testing.T) {
	if seven(5, 3) != 0 {
		t.Fatal("want 0")
	}
}
