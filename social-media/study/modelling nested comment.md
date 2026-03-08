### Using parent id only
Using only parent id most of the time is sufficient but it makes limited to the linear comment.
Just select with post id -> order by parent id or created at then order it at the application level or directly at the app level

Easy write
But harder reads due to recursions

### parent_id + path
But what if we just start storing a path like "1.5.2" defining the depth of a comment?
1 is the root -> 5 is the sub root -> 2 is the comment

Medium writes -> a litte overhead on write and update due to path
But easiser reads -> we materialized the path here(directly wrote the path) instead of recursive CTEs

Select the post by post id ordered by path
then adjust them on the application level

Why parent_id needed?
For easy modification of the path and referencial integrity of the data and having a proper relationship

### Closure table
| ancestor | descendant | depth |
| -------- | ---------- | ----- |
| 1        | 1          | 0     |
| 1        | 5          | 1     |
| 1        | 12         | 2     |
| 5        | 5          | 0     |
| 5        | 12         | 1     |
| 12       | 12         | 0     |

Basically storing each depth from each level

Hard writes
Easy reads