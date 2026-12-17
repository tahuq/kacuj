# kacuj examples

Worked examples for kacuj: each one shows a small input with a symlink trace problem and the exact report it produces.

## Example 1

```
$ kacuj sample1.txt
kacuj: path 1: ok (symlink trace)
```

Exit status: 0.

## Example 2

```
$ kacuj sample2.txt
kacuj: path 2: ok (symlink trace)
```

Exit status: 0.

## Example 3

```
$ kacuj sample3.txt
kacuj: path 3: fix (symlink trace)
```

Exit status: 1.

