package main

import "fmt"

func seven(x, y int) int {
	if x > 0 {
		for i := 0; i < y; i++ {
			if i%2 == 0 && x > 3 {
				return i
			} else if i > 10 || y < 0 {
				return -1
			}
		}
	}
	return x
}

func main() {
	fmt.Println(seven(5, 3))
}
