NAME = push_swap
CC = cc
CFLAGS = -Wall -Wextra -Werror

SRCS =  main.c error_free.c stack_init.c stack_utils.c split.c \
       swap_command.c push_command.c rotate_command.c reverse_rotate_command.c \
	   tiny_sort.c chunk_sort.c stack_utils2.c stack_utils3.c ft_substr.c
OBJS = $(SRCS:.c=.o)

all : $(NAME)

$(NAME): $(OBJS)
	$(CC) $(CFLAGS) -o $(NAME) $(OBJS)
%.o : %.c 
	$(CC) $(CFLAGS) -c $< -o $@ 

clean :
	rm -f $(OBJS)

fclean : clean
	rm -f $(NAME)

re : fclean all

.PHONY : all clean fclean re
