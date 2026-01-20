/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   get_next_line.c                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/06 12:38:37 by fida-sil          #+#    #+#             */
/*   Updated: 2026/01/06 14:31:01 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "get_next_line.h"
#include <limits.h>
#include <stdlib.h>
#include <unistd.h>

char    *get_next_line(int fd)
{
	static char     buffer[BUFFER_SIZE + 1];
	int                     bytes_read;
	char            *line;
	
        line = NULL;
        while (1)
        {
                if (*buffer == 0)
                {
                        bytes_read = read(fd, buffer, BUFFER_SIZE);
                        if (bytes_read < 0)
                                return (free(line), NULL);
                        if (bytes_read == 0)
                                break ;
                        buffer[bytes_read] = '\0';
                }
                line = gnl_strjoin(line, buffer);
                if (clear_n_check(buffer) == 1)
                        break ;
        }
        return (line);
}
