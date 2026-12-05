package main

import (
	"fmt"
	"net/http"
)

func main() {
	http.HandleFunc("/teas", func(w http.ResponseWriter, r *http.Request) { fmt.Fprint(w, "[]") })
	http.ListenAndServe(":8080", nil)
}
