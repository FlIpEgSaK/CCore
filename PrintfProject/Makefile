NAME = libftprintf.a
CC = cc
	CFLAGS = -Wall -Wextra -Werror
SRCS = \
	ft_printf.c print_h.c print_ptr.c \
	print_str.c print_u.c print_int.c
OBJS = $(SRCS:.c=.o)

all = $(NAME)
$(NAME): $(OBJS)
	ar rcs $(NAME) $(OBJS)
%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@
clean:
	rm -f $(OBJS)
fclean: clean
	rm -f $(NAME)
re: fclean all

.PHONY: all clean fclean re

.SILENT::
