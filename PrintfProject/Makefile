NAME = ft_printf.a
LIBFT_DIR = ../LibftProject/Libft
LIBFT = $(LIBFT_DIR)/libft.a
CC = cc
	CFLAGS = -Wall -Wextra -Werror
SRCS = ft_printf.c print_h.c print_ptr.c print_str.c print_u.c print_int.c
INCLUDE = -I. -I$(LIBFT_DIR)
OBJS = $(SRCS:.c=.o)

all : $(NAME)
$(LIBFT):
	make -C $(LIBFT_DIR)
$(NAME): $(LIBFT) $(OBJS)
	cp $(LIBFT) $(NAME)
	ar rcs $(NAME) $(OBJS)
%.o: %.c
	$(CC) $(CFLAGS) $(INCLUDE) -c $< -o $@
clean:
	rm -f $(OBJS)
	make -C $(LIBFT_DIR) clean
fclean: clean
	rm -f $(NAME)
	make -C $(LIBFT_DIR) fclean
re: fclean all

.PHONY: all clean fclean re

.SILENT::
