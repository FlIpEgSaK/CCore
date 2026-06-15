#ifndef PUSH_SWAP_H
# define PUSH_SWAP_H

# include <stdlib.h>
# include <limits.h>
# include <stdbool.h>
# include <unistd.h>
# include <stddef.h>

typedef struct s_stack_node
{
	int					value;
	int					final_index;
	struct s_stack_node	*next;
	struct s_stack_node	*prev;
}		t_stack_node;

typedef struct s_stack
{
	t_stack_node	*head;
	int				size;
}		t_stack;

typedef struct s_merge
{
	t_stack_node	**a;
	t_stack_node	**t;
	int				n;
}	t_merge;

typedef struct s_range
{
	int	l;
	int	m;
	int	r;
}	t_range;

void			free_matrix(char **argv);
void			error_free(t_stack *a, char **argv, bool flag_argc_2);
void			free_stack(t_stack *stack);
int				error_repetition(t_stack_node *a, int nbr);
int				error_syntax(char *str_nbr);

void			stack_init(t_stack *a, char **argv, bool flag_argc_2);

void			tiny_sort(t_stack *a);
void			handle_small(t_stack *a, t_stack *b);
bool			stack_sorted(t_stack_node *stack);

t_stack_node	*find_last_node(t_stack_node *head);
t_stack_node	*find_smallest(t_stack_node *stack);
t_stack_node	*find_biggest(t_stack_node *stack);

void			append_node(t_stack *stack, int nbr);
void			bring_to_top(t_stack *a, int pos);
void			chunk_sort(t_stack *a, t_stack *b);
void			assign_indexes(t_stack_node *a);
char			**ft_split(char const *str, char c);
char			*ft_substr(const char *s, unsigned int start, size_t len);
int				get_position(t_stack_node *stack, int final_index);

void			sa(t_stack *a, bool checker);
void			sb(t_stack *b, bool checker);
void			ss(t_stack *a, t_stack *b, bool checker);
void			ra(t_stack *a, bool checker);
void			rb(t_stack *b, bool checker);
void			rr(t_stack *a, t_stack *b, bool checker);
void			rra(t_stack *a, bool checker);
void			rrb(t_stack *b, bool checker);
void			rrr(t_stack *a, t_stack *b, bool checker);
void			pa(t_stack *a, t_stack *b, bool checker);
void			pb(t_stack *b, t_stack *a, bool checker);

#endif
