#!/bin/bash
echo $PWD
export LD_LIBRARY_PATH="$PWD:$LD_LIBRARY_PATH"
echo $LD_LIBRARY_PATH
var=${PWD%/*}
./${var##*/}
